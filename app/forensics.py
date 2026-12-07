from pathlib import Path
from datetime import datetime, timezone
import json
from .features import sha256_file

EVIDENCE_FILE = Path("evidence/registro.jsonl")

def record_evidence(path: str | Path, action: str = "analysis") -> dict:
    p = Path(path).resolve()
    item = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "path": str(p),
        "size": p.stat().st_size,
        "sha256": sha256_file(p),
        "action": action,
    }
    EVIDENCE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with EVIDENCE_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
    return item
