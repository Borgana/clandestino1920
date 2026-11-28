#!/usr/bin/env python3
"""
preparar_referencias.py — Convierte las capturas de Instagram en fotos de referencia.

Las capturas de la cuenta traen la interfaz de Instagram a la derecha; esto recorta
la zona de la foto y la guarda limpia en assets/referencias/, que es lo que usa
image_client.py para que las imágenes generadas se parezcan al local de verdad.

Uso:  python preparar_referencias.py
      (ejecútalo cada vez que añadas capturas nuevas a data/)
"""

from pathlib import Path

from PIL import Image

DATA = Path(__file__).parent / "data"
OUT = Path(__file__).parent / "assets" / "referencias"

# En las capturas, la foto ocupa algo menos del 60% del ancho (el resto es la ficha)
FRACCION_FOTO = 0.585


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    capturas = sorted(list(DATA.glob("Captura*.png")) + list(DATA.glob("Captura*.jpg")))
    if not capturas:
        print("No hay capturas en data/ (busco 'Captura*.png')")
        return

    hechas = 0
    for p in capturas:
        img = Image.open(p).convert("RGB")
        w, h = img.size
        foto = img.crop((0, 0, int(w * FRACCION_FOTO), h))
        foto.thumbnail((1024, 1024), Image.LANCZOS)
        destino = OUT / f"ref_{p.stem[-6:]}.jpg"
        foto.save(destino, "JPEG", quality=90)
        print(f"  {p.name}  →  {destino.name}  {foto.size[0]}x{foto.size[1]}")
        hechas += 1

    print(f"\n✅ {hechas} referencias en {OUT}")
    print("   Si el recorte se come parte de la foto o deja interfaz, ajusta FRACCION_FOTO.")


if __name__ == "__main__":
    main()
