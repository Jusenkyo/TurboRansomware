from pathlib import Path
import json, shutil
from app.recovery import create_backup, restore_file, MANIFEST, BACKUP_ROOT
from app.lab_crypto import encrypt_copy, decrypt_copy, KEY_FILE
from app.forensics import record_evidence

def run():
    Path("reports").mkdir(exist_ok=True)
    sample = next(Path("data/muestras").rglob("*.txt"))
    # S1: respaldo completo.
    create_backup("data/muestras")
    s1 = restore_file(sample.relative_to("data/muestras").as_posix(), "data/escenarios/S1")
    # S2: simular respaldo parcial eliminando SOLO una copia del sandbox.
    rel = sample.relative_to("data/muestras").as_posix()
    backup_file = BACKUP_ROOT / rel
    if backup_file.exists(): backup_file.unlink()
    try:
        restore_file(rel, "data/escenarios/S2")
        s2 = {"status": "restaurado"}
    except Exception as e:
        s2 = {"status": "revision", "reason": str(e)}
    # S3: archivo cifrado de laboratorio y clave conocida.
    encrypted = Path("data/escenarios/S3/muestra.labenc")
    encrypt_copy(sample, encrypted)
    decrypted = Path("data/escenarios/S3/restaurado.txt")
    decrypt_copy(encrypted, decrypted)
    import hashlib
    s3 = {"decrypted": decrypted.exists(),
          "integrity_ok": hashlib.sha256(sample.read_bytes()).hexdigest() ==
                          hashlib.sha256(decrypted.read_bytes()).hexdigest()}
    # S4: no se intenta romper el cifrado; se preserva evidencia y escala.
    s4 = {"status": "revision_manual",
          "evidence": record_evidence(encrypted, "S4_preservacion"),
          "message": "Sin respaldo ni clave, conservar evidencia y escalar."}
    results = {"S1_respaldo_integro": s1, "S2_respaldo_parcial": s2,
               "S3_clave_laboratorio": s3, "S4_sin_respaldo_ni_clave": s4}
    Path("reports/resultado_escenarios.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(results, indent=2, ensure_ascii=False))
if __name__ == "__main__":
    run()
