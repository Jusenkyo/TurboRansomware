from pathlib import Path
import json, shutil
from .features import sha256_file

BACKUP_ROOT = Path("backups/files")
MANIFEST = Path("backups/manifest.json")

def create_backup(source_dir: str | Path = "data/muestras") -> dict:
    src = Path(source_dir)
    BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for p in src.rglob("*"):
        if p.is_file():
            rel = p.relative_to(src).as_posix()
            target = BACKUP_ROOT / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            manifest[rel] = {"sha256": sha256_file(target), "size": target.stat().st_size}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

def restore_file(relative_path: str, destination_dir: str | Path = "data/restaurados") -> dict:
    # Impide rutas absolutas y traversal fuera del repositorio de respaldo.
    rel = Path(relative_path)
    if rel.is_absolute() or ".." in rel.parts:
        raise ValueError("Ruta relativa no permitida.")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    key = rel.as_posix()
    if key not in manifest:
        raise FileNotFoundError("El archivo no está en el manifiesto del respaldo.")
    source = (BACKUP_ROOT / rel).resolve()
    if BACKUP_ROOT.resolve() not in source.parents:
        raise ValueError("Ruta de respaldo no válida.")
    if sha256_file(source) != manifest[key]["sha256"]:
        raise ValueError("El respaldo no supera la verificación SHA-256.")
    dest = Path(destination_dir) / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dest)
    restored_hash = sha256_file(dest)
    return {"restored_to": str(dest), "sha256": restored_hash,
            "integrity_ok": restored_hash == manifest[key]["sha256"]}
