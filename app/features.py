from pathlib import Path
import hashlib
import math
from collections import Counter

def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def extract_features(path: str | Path) -> dict:
    p = Path(path)
    data = p.read_bytes()
    n = len(data)
    counts = Counter(data)
    entropy = -sum((c/n) * math.log2(c/n) for c in counts.values()) if n else 0.0
    # Estadístico chi-cuadrado frente a una distribución uniforme de bytes.
    expected = n / 256 if n else 0
    chi2 = sum(((counts.get(i, 0) - expected) ** 2) / expected
               for i in range(256)) if expected else 0.0
    printable = sum(32 <= b <= 126 or b in (9, 10, 13) for b in data)
    nulls = data.count(0)
    ext = p.suffix.lower()
    known = [b"%PDF", b"PK\x03\x04", b"\x89PNG", b"\xff\xd8\xff", b"GIF8"]
    signature_match = int(any(data.startswith(sig) for sig in known))
    return {
        "size": n,
        "entropy": entropy,
        "chi2": chi2,
        "printable_ratio": printable / n if n else 0.0,
        "null_ratio": nulls / n if n else 0.0,
        "signature_match": signature_match,
        "extension_length": len(ext),
    }

FEATURE_COLUMNS = [
    "size", "entropy", "chi2", "printable_ratio",
    "null_ratio", "signature_match", "extension_length"
]
