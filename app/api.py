from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .orchestrator import analyze_and_recommend

app = FastAPI(title="Prototipo de análisis forense y recuperación",
              version="1.0.0",
              description="Servicio local para archivos de laboratorio. No ejecuta archivos.")

class AnalyzeRequest(BaseModel):
    path: str
    backup_relative_path: str | None = None
    lab_key_available: bool = False

@app.get("/health")
def health():
    return {"status": "ok", "mode": "laboratorio_local"}

@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    p = Path(request.path).resolve()
    allowed_roots = [Path("data").resolve()]
    if not any(root == p or root in p.parents for root in allowed_roots):
        raise HTTPException(400, "Por seguridad solo se analizan archivos dentro de data/.")
    if not p.is_file():
        raise HTTPException(404, "Archivo no encontrado.")
    try:
        return analyze_and_recommend(str(p), request.backup_relative_path,
                                     request.lab_key_available)
    except FileNotFoundError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, str(e))
