#!/usr/bin/env python3
"""
preparar_entrega.py — deja la demo lista para pasar a otra persona.

Crea la carpeta ENTREGA/ con todo lo que se puede abrir sin instalar nada:

    presentacion.html   la presentación (10 diapositivas)
    demo.html           la carta y la galería de carruseles, con los datos incrustados
    agentes.html        la sala de los seis agentes (arranca sola en bucle)
    img/ data/          lo que necesitan

Los datos van dentro del HTML, así que funciona con doble clic (file://) y sin
conexión. Al final lo empaqueta todo en un ZIP.
"""

from __future__ import annotations

import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent
WEB = ROOT / "web"
TEMPLATES = ROOT / "templates"
SALIDA = ROOT / "ENTREGA"


def _inline(html: str, ruta_json: str, variable: str) -> str:
    """Sustituye un fetch('data/x.json') por los datos incrustados."""
    datos = (WEB / ruta_json).read_text(encoding="utf-8")
    patron = f"fetch('{ruta_json}').then(r => r.json())"
    if patron not in html:
        return html
    html = html.replace(patron, f"Promise.resolve({variable})", 1)
    bloque = f"<script>const {variable} = {datos};</script>\n"
    return html.replace("</head>", bloque + "</head>", 1)


def main() -> int:
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    shutil.copytree(WEB, SALIDA)

    # la presentación, tal cual
    (SALIDA / "index.html").rename(SALIDA / "presentacion.html")

    # la demo, con los datos dentro
    demo = (SALIDA / "demo.html").read_text(encoding="utf-8")
    demo = _inline(demo, "data/carruseles.json", "DATOS_CARRUSELES")
    demo = _inline(demo, "data/carta.json", "DATOS_CARTA")
    (SALIDA / "demo.html").write_text(demo, encoding="utf-8")

    # la sala de agentes: se copia y se le añade el arranque automático en local
    agentes = (TEMPLATES / "agentes.html").read_text(encoding="utf-8")
    arranque = (
        "<script>\n"
        "if (location.protocol === 'file:' && !location.search.includes('sim')) {\n"
        "  setTimeout(function(){ if (typeof arrancarGuion === 'function') arrancarGuion(4); }, 900);\n"
        "}\n"
        "</script>\n"
    )
    agentes = agentes.replace("</body>", arranque + "</body>", 1)
    (SALIDA / "agentes.html").write_text(agentes, encoding="utf-8")

    # aviso para quien lo abra
    (SALIDA / "LEER_PRIMERO.txt").write_text(
        "DEMO · CLANDESTINO 1920\n"
        "======================\n\n"
        "Para verla:\n"
        "  1. Abre  presentacion.html  (doble clic).  Teclas: flechas para avanzar,\n"
        "     N para las notas del orador, F para pantalla completa.\n"
        "  2. Abre  demo.html          la carta del bar y los carruseles ya generados.\n"
        "  3. Abre  agentes.html       los seis agentes trabajando en el bar.\n\n"
        "No hace falta internet, ni instalar nada, ni Python: son páginas web sueltas.\n"
        "Si el navegador pregunta, ábrelas con Chrome o Edge.\n\n"
        "Todo el sistema real (el que genera los carruseles con las IAs) corre en el\n"
        "ordenador del autor: aquí se entrega la presentación y los resultados ya hechos.\n",
        encoding="utf-8",
    )

    # ZIP
    zip_path = ROOT / "ENTREGA_clandestino1920.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SALIDA.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(SALIDA))

    peso = zip_path.stat().st_size / 1024 / 1024
    print(f"✅ {SALIDA}")
    print(f"✅ {zip_path}  ({peso:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
