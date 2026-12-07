from pathlib import Path
import csv
from app.features import extract_features, FEATURE_COLUMNS
from app.lab_crypto import encrypt_copy
SRC = Path("data/muestras")
OUT = Path("data/generated")
ENC = OUT/"cifrados"
ENC.mkdir(parents=True, exist_ok=True)
rows = []
for p in SRC.rglob("*"):
    if not p.is_file(): continue
    f = extract_features(p)
    rows.append({**f, "label": 0})
    encrypted = ENC/(p.name + ".labenc")
    encrypt_copy(p, encrypted)
    ef = extract_features(encrypted)
    rows.append({**ef, "label": 1})
Path("data").mkdir(exist_ok=True)
with open("data/dataset.csv", "w", newline="", encoding="utf-8") as fp:
    writer = csv.DictWriter(fp, fieldnames=FEATURE_COLUMNS+["label"])
    writer.writeheader()
    writer.writerows(rows)
print(f"Dataset generado: {len(rows)} registros; {len(rows)//2} pares.")
