from pathlib import Path
import json, zipfile, struct, zlib
ROOT = Path("data/muestras")
ROOT.mkdir(parents=True, exist_ok=True)
(ROOT/"texto").mkdir(exist_ok=True)
(ROOT/"documentos").mkdir(exist_ok=True)
(ROOT/"imagenes").mkdir(exist_ok=True)
(ROOT/"comprimidos").mkdir(exist_ok=True)
for i in range(30):
    (ROOT/"texto"/f"nota_{i:02}.txt").write_text(
        (f"Informe de laboratorio numero {i}. Este archivo contiene texto benigno. " * (8+i)),
        encoding="utf-8")
    (ROOT/"documentos"/f"registro_{i:02}.json").write_text(
        json.dumps({"id": i, "tipo": "muestra", "estado": "valido",
                    "descripcion": "Datos sintéticos para pruebas"}, indent=2),
        encoding="utf-8")
    # PNG válido mínimo con píxeles sintéticos.
    w, h = 32, 32
    raw = b"".join(b"\x00" + bytes([(x*7+i)%256 for x in range(w) for _ in range(3)])
                   for _ in range(h))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data)&0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B",w,h,8,2,0,0,0))
           + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    (ROOT/"imagenes"/f"imagen_{i:02}.png").write_bytes(png)
    with zipfile.ZipFile(ROOT/"comprimidos"/f"paquete_{i:02}.zip", "w") as z:
        z.writestr("contenido.txt", f"Contenido comprimido de prueba {i} " * 20)
print(f"Muestras creadas en {ROOT.resolve()}")
