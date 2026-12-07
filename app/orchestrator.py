from pathlib import Path
from .model import classify
from .forensics import record_evidence
from .recovery import restore_file
from .lab_crypto import decrypt_copy

def analyze_and_recommend(path: str, relative_backup_path: str | None = None,
                          lab_key_available: bool = False) -> dict:
    p = Path(path)
    before = record_evidence(p, "before_analysis")
    result = classify(p)
    after_hash = record_evidence(p, "after_analysis")["sha256"]
    if before["sha256"] != after_hash:
        raise RuntimeError("La evidencia cambió durante el análisis.")
    recommendation = "ninguna: archivo clasificado como íntegro"
    recovery = None
    if result["state"] == "cifrado":
        if relative_backup_path:
            try:
                recovery = restore_file(relative_backup_path)
                recommendation = "restauracion_desde_respaldo"
            except (FileNotFoundError, ValueError) as exc:
                recommendation = f"revision_manual: respaldo no utilizable ({exc})"
        elif lab_key_available:
            recommendation = "descifrado_con_clave_de_laboratorio"
        else:
            recommendation = "revision_manual: no hay respaldo ni clave conocida"
    return {
        "file": str(p), "classification": result, "recommendation": recommendation,
        "recovery": recovery, "evidence_sha256": before["sha256"],
        "evidence_unchanged": before["sha256"] == after_hash
    }
