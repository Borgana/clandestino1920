#!/usr/bin/env python3
"""
video_scene.py — los fotogramas de la escena de vertido.

Genera tres imágenes encadenadas con Gemini para que el vídeo parezca un
vertido continuo:

    1) copa vacía con hielo y el barman con la botella en la mano
    2) el chorro cayendo en la copa
    3) el cóctel terminado, con su garnish

La segunda y la tercera se generan usando la primera como referencia, para que
la copa, la luz y el encuadre no cambien entre fotogramas.

Uso:
    python video_scene.py "Dry Martini"
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

from image_client import generate_image, referencias_por_defecto

ROOT = Path(__file__).parent
SALIDA = ROOT / "videos" / "escenas"


def _slug(nombre: str) -> str:
    sin = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", sin.lower()).strip("_")


def ficha(nombre: str) -> dict:
    items = json.loads((ROOT / "data" / "carta.json").read_text(encoding="utf-8"))
    for it in items:
        if it["nombre"].strip().lower() == nombre.strip().lower():
            return it
    for it in items:
        if nombre.strip().lower() in it["nombre"].strip().lower():
            return it
    raise SystemExit(f"No encuentro «{nombre}» en la carta")


# Encuadre fijo: es lo que permite empalmar los tres fotogramas sin que salte
BASE = (
    "Vertical 9:16 photograph, camera locked at bar-counter height, same framing in "
    "all shots. Inside Clandestino 1920, a tiny 1920s speakeasy: dark walnut counter, "
    "warm tungsten pendant lamp above, brass foot rail, faint red neon far in the "
    "out-of-focus background. Shallow depth of field, film grain, no text, no people's "
    "faces, only the bartender's hand and forearm in a white shirt with rolled sleeve."
)


def generar_escena(nombre: str, log=print) -> list[Path]:
    it = ficha(nombre)
    tema = it["nombre"]
    carpeta = SALIDA / _slug(tema)
    carpeta.mkdir(parents=True, exist_ok=True)
    refs = referencias_por_defecto()

    pasos = [
        ("kf_01.jpg",
         f"A chilled coupe glass filled with clear ice cubes stands empty on the counter. "
         f"A hand holds a bottle of gin above it, about to pour. No liquid in the glass yet. {BASE}",
         None),
        ("kf_02.jpg",
         f"Same glass, same hand and bottle, same framing. A thin amber stream of liquid is "
         f"pouring from the bottle into the glass, splashing over the ice, droplets catching "
         f"the light. Half full. {BASE}",
         "kf_01.jpg"),
        ("kf_03.jpg",
         f"Same glass in the same place, now full: a crystal-clear {tema.lower()} with a "
         f"lemon twist on the rim, condensation on the glass, the hand withdrawing out of "
         f"frame. {BASE}",
         "kf_01.jpg"),
    ]

    rutas = []
    for nombre_archivo, prompt, usa in pasos:
        destino = carpeta / nombre_archivo
        if destino.exists():
            log(f"  · {nombre_archivo} ya estaba, se reutiliza")
            rutas.append(destino)
            continue
        extra = [carpeta / usa] if usa else []
        log(f"  · generando {nombre_archivo}…")
        generate_image(prompt, destino, refs=refs + extra)
        rutas.append(destino)

    log(f"✅ {len(rutas)} fotogramas en {carpeta}")
    return rutas


def main() -> int:
    if len(sys.argv) < 2:
        print('Uso: python video_scene.py "Dry Martini"')
        return 2
    for p in generar_escena(sys.argv[1]):
        print(" ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
