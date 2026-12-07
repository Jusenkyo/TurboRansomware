# Prototipo seguro de recuperación y análisis forense

Implementación académica basada en el documento del proyecto. Está diseñada para ejecutarse
únicamente con archivos de laboratorio y en una máquina de pruebas.

## Alcance y seguridad

- No contiene ransomware real ni ejecuta muestras maliciosas.
- El cifrado de laboratorio usa Fernet y solo transforma copias dentro de `data/generated/`.
- No hay propagación, persistencia, borrado de copias, modificación masiva del equipo ni acceso a red.
- La API escucha por defecto en `127.0.0.1`.
- El análisis calcula hashes antes y después; no modifica el archivo analizado.
- La restauración se hace en un directorio distinto, nunca encima del archivo de origen.

## 1. Preparación (Windows)

Instala Python 3.10 o superior. Abre PowerShell en esta carpeta y ejecuta:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si PowerShell bloquea la activación, puedes ejecutar los comandos usando
`.venv\Scripts\python.exe` directamente.

## 2. Crear muestras benignas

```powershell
python scripts\crear_muestras.py
```

Se generan documentos, texto, imágenes sintéticas y archivos comprimidos de prueba en
`data/muestras/`.

## 3. Generar conjunto de datos y entrenar los modelos

```powershell
python scripts\preparar_dataset.py
python scripts\entrenar_modelo.py
```

El conjunto incluye muestras originales y copias transformadas mediante cifrado de
laboratorio con clave conocida. Se comparan Random Forest y Gradient Boosting con división
estratificada 80/20 y validación cruzada de cinco pliegues cuando el tamaño lo permite.
El modelo se guarda en `models/`.

## 4. Crear respaldo verificable

```powershell
python scripts\crear_respaldo.py
```

Crea una copia en `backups/` y un manifiesto SHA-256. No modifica los archivos originales.

## 5. Ejecutar el servicio

```powershell
uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Documentación interactiva: http://127.0.0.1:8000/docs

Ejemplo de análisis:
```powershell
curl.exe -X POST "http://127.0.0.1:8000/analyze" `
  -H "Content-Type: application/json" `
  -d "{\"path\":\"data/generated/cifrados/ejemplo.txt\"}"
```

## 6. Probar escenarios S1-S4

```powershell
python scripts\ejecutar_escenarios.py
```

- **S1:** respaldo completo e íntegro: restaura y verifica hash.
- **S2:** respaldo parcial: restaura solo los archivos disponibles y reporta faltantes.
- **S3:** sin respaldo: descifra únicamente con la clave de laboratorio disponible.
- **S4:** sin respaldo ni clave: conserva evidencia y recomienda revisión manual.

## 7. Panel de reporte

Abre `reports/index.html` en el navegador. Los resultados de las pruebas se guardan
en `reports/resultado_escenarios.json`.

## Estructura

```text
app/
  features.py       extracción de características y hashes
  lab_crypto.py     cifrado/descifrado benigno de laboratorio
  forensics.py      registro JSONL de evidencia
  recovery.py       restauración y verificación de respaldo
  model.py          entrenamiento, carga y clasificación
  api.py            servicio FastAPI local
  orchestrator.py   política de decisión S1-S4
scripts/
  crear_muestras.py
  preparar_dataset.py
  entrenar_modelo.py
  crear_respaldo.py
  ejecutar_escenarios.py
data/
backups/
evidence/
reports/
```

## Nota metodológica

La IA clasifica archivos sospechosos; no rompe cifrado robusto ni recupera claves por sí
sola. La recuperación real depende de respaldos íntegros o de una clave/descifrador legítimo.
Los resultados de esta implementación son experimentales y no deben presentarse como
mediciones hasta ejecutar las pruebas en el entorno definido.
