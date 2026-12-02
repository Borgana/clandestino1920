#!/usr/bin/env python3
"""
video_agent.py — el séptimo agente: convierte un carrusel en un reel vertical.

Coge una carpeta de carruseles/ y monta un MP4 1080x1920 con Remotion.
Si Remotion no está disponible, cae a un montaje con ffmpeg.

Uso:
    python video_agent.py carruseles/margarita_20261128-105523
    python video_agent.py carruseles/margarita_... --salida videos/reel.mp4

Sale por pantalla el progreso y, al final, la ruta del MP4.
"""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
VIDEO = ROOT / "video"
HASHTAGS = "#clandestino1920 #salamanca #callezamora66"


# ───────────────────────── utilidades ─────────────────────────
def raiz_node() -> tuple[Path | None, Path | None]:
    """Devuelve (node.exe, npm-cli.js) buscando donde Hermes trae Node."""
    candidatos = [shutil.which("node"), shutil.which("node.exe")]
    candidatos += [
        r"C:\Program Files\WindowsApps\NousResearch.HermesBundled_2026.6864.2132.0_x64__e60prshbsznhj"
        r"\app\resources\agent-payload\tools\node-26.7.0-win32-x64\node.exe",
        r"C:\Program Files\nodejs\node.exe",
    ]
    for c in candidatos:
        if not c:
            continue
        node = Path(c)
        if node.exists():
            npm = node.parent / "node_modules" / "npm" / "bin" / "npm-cli.js"
            return node, (npm if npm.exists() else None)
    return None, None


def cli_remotion() -> Path | None:
    """Entry point del CLI de Remotion dentro de video/node_modules."""
    for rel in ("@remotion/cli/remotion-cli.js", "@remotion/cli/dist/index.js"):
        p = VIDEO / "node_modules" / rel
        if p.exists():
            return p
    return None


def chrome_exe() -> str | None:
    """Remotion necesita un navegador: usamos el Chrome que ya hay instalado."""
    for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"):
        if Path(c).exists():
            return c
    return None


def _slug(nombre: str) -> str:
    import re
    import unicodedata
    sin = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", sin.lower()).strip("_")


def _b64(path: Path) -> str:
    datos = base64.b64encode(path.read_bytes()).decode()
    return f"data:image/jpeg;base64,{datos}"


def leer_carrusel(carpeta: Path) -> dict:
    """Saca los slides, los títulos y el pie de foto de la carpeta del carrusel."""
    info = json.loads((carpeta / "info.json").read_text(encoding="utf-8"))
    slides = []
    for i, s in enumerate(info["slides"], start=1):
        # las crudas (.raw) no llevan texto encima: el reel pone el suyo
        limpia = carpeta / f"foto_{i:02d}.jpg"
        cruda = carpeta / ".raw" / f"raw_{i:02d}.png"
        montada = carpeta / f"slide_{i:02d}.jpg"
        img = limpia if limpia.exists() else (cruda if cruda.exists() else montada)
        if not img.exists():
            continue
        slides.append({
            "src": _b64(img),
            "titulo": s.get("titulo", ""),
            "texto": s.get("texto", ""),
        })
    pie = (carpeta / "caption.txt")
    caption = ""
    if pie.exists():
        lineas = [l.strip() for l in pie.read_text(encoding="utf-8").splitlines() if l.strip()]
        # el pie útil son las dos primeras líneas en español
        caption = "\n".join(lineas[:2]) if lineas else ""
    return {"tema": info.get("tema", ""), "slides": slides,
            "caption": caption, "hashtags": HASHTAGS}


# ───────────────────────── Remotion ─────────────────────────
def montar_remotion(datos: dict, salida: Path, log=print,
                    composicion: str = "Reel", archivo_props: str = "props.json") -> bool:
    node, _ = raiz_node()
    cli = cli_remotion()
    if not node or not cli:
        log("⚠ Remotion no está instalado todavía (falta video/node_modules).")
        return False

    props = VIDEO / archivo_props
    props.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    salida.parent.mkdir(parents=True, exist_ok=True)

    partes = [f'"{node}"', f'"{cli}"', "render", "src/index.ts", composicion, f'"{salida}"',
              f'--props="{props}"', "--codec=h264", "--concurrency=2", "--log=error"]
    chrome = chrome_exe()
    if chrome:
        partes.append(f'--browser-executable="{chrome}"')
    cmd = " ".join(partes)
    log("🎬 Remotion: montando el reel (1080×1920)…")
    # shell=True: en Windows el antivirus bloquea lanzar node.exe directamente desde Python
    proc = subprocess.run(cmd, cwd=str(VIDEO), shell=True, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        log("✗ Remotion ha fallado:")
        cola = (proc.stderr or proc.stdout or "").strip().splitlines()[-12:]
        for l in cola:
            log("   " + l)
        return False
    return salida.exists()


# ───────────────────────── ffmpeg (reserva) ─────────────────────────
def montar_ffmpeg(datos: dict, salida: Path, log=print) -> bool:
    ff = shutil.which("ffmpeg")
    if not ff:
        log("⚠ ffmpeg no está en el PATH.")
        return False
    carpeta_tmp = salida.parent / "_reel_tmp"
    carpeta_tmp.mkdir(parents=True, exist_ok=True)
    imgs = []
    for i, s in enumerate(datos["slides"], start=1):
        raw = s["src"].split(",", 1)[1]
        p = carpeta_tmp / f"{i:02d}.jpg"
        p.write_bytes(base64.b64decode(raw))
        imgs.append(p)
    if not imgs:
        return False
    lista = carpeta_tmp / "lista.txt"
    with lista.open("w", encoding="utf-8") as f:
        for p in imgs:
            f.write(f"file '{p.as_posix()}'\n")
            f.write("duration 2.6\n")
        f.write(f"file '{imgs[-1].as_posix()}'\n")
    log("🎬 ffmpeg: montando el reel de reserva…")
    cmd = [ff, "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
           "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                  "zoompan=z='min(zoom+0.0007,1.15)':d=1:s=1080x1920:fps=30,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(salida)]
    proc = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        log("✗ ffmpeg falló: " + (proc.stderr or "")[-400:])
        return False
    return salida.exists()


def main() -> int:
    ap = argparse.ArgumentParser(description="Carrusel → reel vertical")
    ap.add_argument("carrusel", nargs="?", default="",
                    help="carpeta dentro de carruseles/")
    ap.add_argument("--salida", default="", help="ruta del mp4")
    ap.add_argument("--escena", default="",
                    help="genera los fotogramas de vertido de un cóctel y monta el vídeo")
    ap.add_argument("--solo-props", action="store_true",
                    help="solo escribe video/props.json y sale (lo usa hacer_reel.cmd)")
    args = ap.parse_args()

    # ── modo escena: tres fotogramas encadenados (copa → vertido → cóctel) ──
    if args.escena:
        from video_scene import generar_escena
        print(f"🎬 Escena de vertido: «{args.escena}»")
        rutas = generar_escena(args.escena)
        datos = {"escena": [_b64(p) for p in rutas], "tema": args.escena,
                 "marca": "CLANDESTINO 1920"}
        if args.solo_props:
            destino = VIDEO / "props_vertido.json"
            destino.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
            print(f"props_vertido.json listo ({destino.stat().st_size // 1024} KB)")
            return 0
        salida = Path(args.salida) if args.salida else (
            ROOT / "videos" / f"vertido_{_slug(args.escena)}.mp4")
        if not montar_remotion(datos, salida, composicion="Vertido",
                               archivo_props="props_vertido.json"):
            return 1
        print(f"✅ {salida}")
        return 0

    carpeta = Path(args.carrusel)
    if not carpeta.is_absolute():
        carpeta = ROOT / carpeta
    if not (carpeta / "info.json").exists():
        print(f"No encuentro {carpeta}/info.json")
        return 2

    datos = leer_carrusel(carpeta)
    salida = Path(args.salida) if args.salida else (ROOT / "videos" / f"reel_{carpeta.name}.mp4")

    print(f"🎥 Reel de «{datos['tema']}» · {len(datos['slides'])} slides")

    if args.solo_props:
        destino = VIDEO / "props.json"
        destino.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        print(f"props.json listo ({destino.stat().st_size // 1024} KB)")
        return 0
    ok = montar_remotion(datos, salida)
    if not ok:
        print("… probando con ffmpeg")
        ok = montar_ffmpeg(datos, salida)
    if not ok:
        print("❌ No se ha podido montar el reel.")
        return 1

    tam = salida.stat().st_size / 1024 / 1024
    print(f"✅ {salida}  ({tam:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
