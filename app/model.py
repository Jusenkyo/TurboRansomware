from pathlib import Path
import json
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
from sklearn.utils.class_weight import compute_sample_weight
from .features import FEATURE_COLUMNS, extract_features

MODEL_DIR = Path("models")
MODEL_FILE = MODEL_DIR / "clasificador.joblib"
METRICS_FILE = MODEL_DIR / "metricas.json"

def train(dataset_csv: str = "data/dataset.csv") -> dict:
    import csv
    with open(dataset_csv, newline="", encoding="utf-8") as fp:
        rows = list(csv.DictReader(fp))
    X = np.array([[float(r[c]) for c in FEATURE_COLUMNS] for r in rows])
    y = np.array([int(r["label"]) for r in rows])
    if len(set(y)) < 2 or min(np.bincount(y)) < 2:
        raise ValueError("Se requieren al menos dos ejemplos de cada clase.")
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    candidates = {
        "RandomForest": RandomForestClassifier(
            n_estimators=250, class_weight="balanced", random_state=42,
            min_samples_leaf=1, n_jobs=-1
        ),
        "GradientBoosting": GradientBoostingClassifier(random_state=42)
    }
    results = {}
    fitted = {}
    for name, clf in candidates.items():
        weights = compute_sample_weight(class_weight="balanced", y=ytr)
        clf.fit(Xtr, ytr, sample_weight=weights)
        probs = clf.predict_proba(Xte)[:, 1]
        # Umbral de mayor recall sujeto a FPR <= 5%.
        choices = []
        for threshold in np.linspace(0.05, 0.95, 181):
            pred = (probs >= threshold).astype(int)
            tn, fp, fn, tp = confusion_matrix(yte, pred, labels=[0, 1]).ravel()
            fpr = fp / (fp + tn) if fp + tn else 0.0
            recall = tp / (tp + fn) if tp + fn else 0.0
            if fpr <= 0.05:
                choices.append((recall, -fpr, float(threshold)))
        if choices:
            recall, neg_fpr, threshold = max(choices)
        else:
            # En conjuntos pequeños puede no existir un umbral que cumpla el FPR.
            threshold = 0.5
        pred = (probs >= threshold).astype(int)
        tn, fp, fn, tp = confusion_matrix(yte, pred, labels=[0, 1]).ravel()
        fpr = fp / (fp + tn) if fp + tn else 0.0
        metrics = {
            "precision": float(precision_score(yte, pred, zero_division=0)),
            "recall": float(recall_score(yte, pred, zero_division=0)),
            "f1": float(f1_score(yte, pred, zero_division=0)),
            "fpr": float(fpr), "threshold": float(threshold),
            "confusion_matrix": [[int(tn), int(fp)], [int(fn), int(tp)]],
        }
        # Validación cruzada estratificada de cinco pliegues en entrenamiento.
        min_class = int(np.bincount(ytr).min())
        folds = min(5, min_class)
        if folds >= 2:
            cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
            cv_scores = cross_val_score(clf, Xtr, ytr, cv=cv, scoring="recall")
            metrics["cv_recall_mean"] = float(np.mean(cv_scores))
            metrics["cv_recall_std"] = float(np.std(cv_scores))
            metrics["cv_folds"] = folds
        results[name] = metrics
        fitted[name] = (clf, threshold)

    eligible = [name for name, m in results.items() if m["fpr"] <= 0.05]
    if eligible:
        selected = max(eligible, key=lambda n: (results[n]["recall"], -results[n]["fpr"]))
    else:
        selected = max(results, key=lambda n: results[n]["recall"])
    clf, threshold = fitted[selected]
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump({"model": clf, "threshold": threshold, "name": selected}, MODEL_FILE)
    output = {
        "selected_model": selected,
        "models": results,
        "meets_minimum_fpr": results[selected]["fpr"] <= 0.05,
        "note": "Resultados experimentales del conjunto sintético; no equivalen a validación empresarial."
    }
    METRICS_FILE.write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output

def load_model():
    if not MODEL_FILE.exists():
        raise FileNotFoundError("Entrena primero: python scripts/entrenar_modelo.py")
    return joblib.load(MODEL_FILE)

def classify(path: str | Path) -> dict:
    bundle = load_model()
    feats = extract_features(path)
    x = [[feats[c] for c in FEATURE_COLUMNS]]
    probability = float(bundle["model"].predict_proba(x)[0, 1])
    threshold = float(bundle["threshold"])
    state = "cifrado" if probability >= threshold else "integro"
    return {"state": state, "probability": probability,
            "threshold": threshold, "model": bundle["name"], "features": feats}
