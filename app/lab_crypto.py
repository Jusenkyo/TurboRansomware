"""Cifrado reversible exclusivamente para muestras de laboratorio."""
from pathlib import Path
from cryptography.fernet import Fernet

KEY_FILE = Path("data/lab_fernet.key")

def get_or_create_key() -> bytes:
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    if KEY_FILE.exists():
        return KEY_FILE.read_bytes()
    key = Fernet.generate_key()
    KEY_FILE.write_bytes(key)
    return key

def encrypt_copy(source: str | Path, destination: str | Path) -> None:
    src, dst = Path(source), Path(destination)
    dst.parent.mkdir(parents=True, exist_ok=True)
    token = Fernet(get_or_create_key()).encrypt(src.read_bytes())
    dst.write_bytes(token)

def decrypt_copy(source: str | Path, destination: str | Path) -> None:
    src, dst = Path(source), Path(destination)
    if not KEY_FILE.exists():
        raise FileNotFoundError("No existe la clave de laboratorio.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    clear = Fernet(KEY_FILE.read_bytes()).decrypt(src.read_bytes())
    dst.write_bytes(clear)
