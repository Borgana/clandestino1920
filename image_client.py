#!/usr/bin/env python3
"""
image_client.py — Genera las fotos de los slides con Gemini (nano banana),
usando las fotos reales del local como referencia visual.

Las referencias son las capturas de la cuenta de Instagram, recortadas a la zona
de la foto y guardadas en assets/referencias/. Se envían junto al prompt para que
la IA copie la luz, los materiales y el color del bar, no una idea genérica.

Uso suelto:
    python image_client.py "copa de whisky bajo luz ámbar" salida.png
"""

import base64
import io
import os
import sys
import time
from pathlib import Path

import requests
from PIL import Image

ENV_PATH = Path(__file__).parent / ".env"
if ENV_PATH.exists():
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("Falta GEMINI_API_KEY en .env")

MODEL = os.environ.get("IMAGE_MODEL", "gemini-2.5-flash-image")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

REF_DIR = Path(__file__).parent / "assets" / "referencias"

# Lo que hace que la foto parezca del local y no de un bar cualquiera.
STYLE = (
    "Photograph taken inside Clandestino 1920, a tiny 1920s speakeasy in Salamanca (Spain). "
    "Match the reference photos: near-total darkness, a single warm tungsten source "
    "(yellow enamel dome pendant lamps over the bar), glossy dark-red varnished wooden counter "
    "with long reflections, polished brass foot rail, backlit bottles, old wooden beams, "
    "a faint red neon glow far in the out-of-focus background. "
    "Fine film grain, deep but not crushed blacks, warm amber highlights. "
    "Shot on 35mm at f/1.8, camera at counter height, off-centre composition, shallow focus. "
    "SIMPLE, TIGHT FRAMING: only the cocktail, the counter surface, a brass detail, a pendant "
    "lamp, a coaster, some bottles or the edge of one small round wooden table. "
    "Do NOT invent furniture, layout, rooms, chairs, tablecloths or restaurant tables: the only "
    "furniture allowed is what appears in the reference photos. No wide views of the room, "
    "no signage, no lettering, no menus, no price tags, no telephone numbers, no logos. "
    "No daylight, no white background, no studio lighting, no flash, no text, no watermark, "
    "no people, no visible faces."
)

# Referencias por defecto: la barra con las lámparas y la sala con las mesas.
DEFAULT_REFS = ["ref_101429.jpg", "ref_101721.jpg"]


def referencias_por_defecto() -> list[Path]:
    refs = [REF_DIR / n for n in DEFAULT_REFS if (REF_DIR / n).exists()]
    return refs or sorted(REF_DIR.glob("*.jpg"))[:2]


def _b64_ref(path: Path, max_px: int = 768) -> str:
    """Reduce y codifica la referencia en base64 (menos tokens, misma información)."""
    img = Image.open(path).convert("RGB")
    img.thumbnail((max_px, max_px), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def _post_with_retry(url: str, body: dict, attempts: int = 4) -> requests.Response:
    """POST con reintentos: en Windows el DNS falla a ratos y no queremos perder el plano."""
    last = None
    for i in range(attempts):
        try:
            r = requests.post(
                url,
                headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
                json=body,
                timeout=180,
            )
            if r.status_code in (429, 500, 502, 503, 504) and i < attempts - 1:
                last = RuntimeError(f"Gemini ERROR {r.status_code}: {r.text[:200]}")
                time.sleep(3 * (i + 1))
                continue
            return r
        except requests.exceptions.ConnectionError as e:
            last = e
            print(f"  ⚠ conexión/DNS falló (intento {i+1}/{attempts}), reintento...")
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"No se pudo conectar con Gemini tras {attempts} intentos: {last}")


def generate_image(prompt: str, output_path: Path, style: str = STYLE,
                   refs: list[Path] | None = None, detalle: str = "") -> Path:
    """
    Genera una imagen 9:16 y la guarda en output_path.

    prompt  : qué se ve (el plano)
    detalle : matiz del objetivo (más producto, más ambiente...). Opcional.
    refs    : fotos del local como referencia. Por defecto, las de assets/referencias.
    """
    if refs is None:
        refs = referencias_por_defecto()

    texto = f"{prompt}."
    if detalle:
        texto += f" {detalle}."
    if refs:
        texto += (" The attached photos are real pictures of this exact bar: copy their lighting, "
                  "materials, colour palette and mood. Do not copy their composition.")
    texto += f" {style}"

    parts: list[dict] = [{"text": texto}]
    for r in refs:
        try:
            parts.append({
                "inline_data": {"mime_type": "image/jpeg", "data": _b64_ref(Path(r))}
            })
        except Exception as e:  # noqa: BLE001
            print(f"  ⚠ referencia {r} no válida: {e}")

    body = {
        "contents": [{"parts": parts}],
        "generationConfig": {"imageConfig": {"aspectRatio": "9:16"}},
    }

    r = _post_with_retry(URL, body)
    if r.status_code != 200:
        raise RuntimeError(f"Gemini ERROR {r.status_code}: {r.text[:400]}")

    data = r.json()
    for p in data["candidates"][0]["content"].get("parts", []):
        inline = p.get("inlineData") or p.get("inline_data")
        if inline:
            raw = base64.b64decode(inline["data"])
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(raw)
            return output_path

    raise RuntimeError(f"Gemini no devolvió imagen: {str(data)[:300]}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print('Uso: python image_client.py "<descripción del plano>" salida.png')
        sys.exit(1)
    out = generate_image(sys.argv[1], Path(sys.argv[2]))
    print(f"💾 {out}")
