#!/usr/bin/env python3
"""
agentes_build.py — Genera templates/agentes.html

La «sala de agentes»: un speakeasy de 1920 en isométrico (SVG puro, sin imágenes
externas) con seis agentes trabajando de verdad. La escena escucha los eventos del
panel (/api/ultimo) y se ilumina el agente que toca.

Ejecuta:  python agentes_build.py
"""

from pathlib import Path

OUT = Path(__file__).parent / "templates" / "agentes.html"

TW, TH = 64, 32
OX, OY = 250, 210
NW, ND = 16, 11
WALL_H = 210

X0 = OX - ND * TW / 2 - 26
Y0 = OY - WALL_H - 8
VIEW_W = (NW + ND) * TW / 2 + 52
VIEW_H = (NW + ND) * TH / 2 + WALL_H + 26


# ─────────────────────────── geometría ────────────────────────────
def iso(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    return (OX + (x - y) * TW / 2, OY + (x + y) * TH / 2 - z)


def pts(ps) -> str:
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in ps)


def poly(ps, fill, opacity=None, stroke=None):
    op = f' opacity="{opacity}"' if opacity else ""
    st = f' stroke="{stroke}" stroke-width="1.2"' if stroke else ""
    return f'<polygon points="{pts(ps)}" fill="{fill}"{op}{st}/>'


def shade(hexcolor: str, factor: float) -> str:
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * factor)))  # noqa: E731
    return f"#{f(r):02x}{f(g):02x}{f(b):02x}"


def box(x, y, w, d, h, color, z0=0.0, top=None, right=None):
    top = top or shade(color, 1.18)
    right = right or shade(color, 0.72)
    left = shade(color, 0.88)
    p00, p10 = iso(x, y, z0 + h), iso(x + w, y, z0 + h)
    p11, p01 = iso(x + w, y + d, z0 + h), iso(x, y + d, z0 + h)
    b10, b11, b01 = iso(x + w, y, z0), iso(x + w, y + d, z0), iso(x, y + d, z0)
    return (poly([p01, p11, b11, b01], left)
            + poly([p10, p11, b11, b10], right)
            + poly([p00, p10, p11, p01], top))


def room_depth(x, y):
    return x + y


# ─────────────────────────── muebles ─────────────────────────────
def desk_svg(x, y, w=1.9, d=0.95, color="#6B3A22", z0=0.0):
    """Mesa de despacho con patas, cajonera y tapa gruesa."""
    out = []
    alto = 40
    for (px, py) in ((x + 0.08, y + 0.08), (x + w - 0.16, y + 0.08),
                     (x + 0.08, y + d - 0.16), (x + w - 0.16, y + d - 0.16)):
        out.append(box(px, py, 0.09, 0.09, alto - 6, shade(color, 0.55), z0=z0))
    out.append(box(x + w - 0.52, y + 0.12, 0.44, d - 0.24, alto - 8, shade(color, 0.8), z0=z0))
    for k in range(3):
        out.append(box(x + w - 0.47, y + 0.16, 0.34, 0.05, 7, "#B9914F", z0=z0 + 6 + k * 10))
    out.append(box(x, y, w, d, 7, color, z0=z0 + alto - 7, top=shade(color, 1.35),
                   right=shade(color, 0.7)))
    out.append(box(x + 0.14, y + 0.14, w - 0.85, d - 0.3, 1.5, "#2E4A34", z0=z0 + alto))
    return "".join(out)


def chair_svg(x, y, color="#4A2C1A", z0=0.0):
    out = []
    for (px, py) in ((x + 0.04, y + 0.04), (x + 0.34, y + 0.04),
                     (x + 0.04, y + 0.34), (x + 0.34, y + 0.34)):
        out.append(box(px, py, 0.06, 0.06, 20, shade(color, 0.6), z0=z0))
    out.append(box(x, y, 0.44, 0.44, 5, color, z0=z0 + 20, top=shade(color, 1.25)))
    out.append(box(x + 0.02, y + 0.02, 0.40, 0.07, 26, shade(color, 0.9), z0=z0 + 24))
    out.append(box(x + 0.06, y + 0.03, 0.32, 0.05, 20, "#5C1F24", z0=z0 + 27))
    return "".join(out)


def stool_svg(x, y, color="#5C1F24"):
    cx, cy = iso(x, y, 0)
    out = []
    for dx in (-12, 0, 12):
        out.append(f'<path d="M{cx:.0f},{cy - 26:.0f} L{cx + dx:.0f},{cy:.0f}" '
                   f'stroke="#8A6B3E" stroke-width="3"/>')
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 28:.0f}" rx="15" ry="8" '
               f'fill="{shade(color, 0.8)}"/>')
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 31:.0f}" rx="15" ry="8" fill="{color}"/>')
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 32:.0f}" rx="10" ry="5" '
               f'fill="{shade(color, 1.35)}"/>')
    return "".join(out)


def table_svg(x, y, r=0.62, color="#6B3A22", tablero=None):
    out = [box(x - 0.07, y - 0.07, 0.14, 0.14, 6, "#3E2415")]
    out.append(box(x - 0.04, y - 0.04, 0.08, 0.08, 20, shade(color, 0.6)))
    cx, cy = iso(x, y, 26)
    rx, ry = r * TW / 1.32, r * TH / 1.32
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
               f'fill="{shade(color, 0.85)}"/>')
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 3:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" '
               f'fill="{shade(color, 1.28)}"/>')
    if tablero:
        out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 3:.0f}" rx="{rx * 0.92:.0f}" '
                   f'ry="{ry * 0.92:.0f}" fill="{tablero}" opacity=".55"/>')
    return "".join(out)


def shelf_bar_svg(x, y, w, d=0.36, alto=156, color="#3A2416", z0=0.0):
    out = [box(x, y, w, d, alto, color, z0=z0)]
    out.append(poly([iso(x + 0.05, y + d + 0.01, z0 + alto - 6), iso(x + w - 0.05, y + d + 0.01, z0 + alto - 6),
                     iso(x + w - 0.05, y + d + 0.01, z0 + 14), iso(x + 0.05, y + d + 0.01, z0 + 14)],
                    "#F0B45A", opacity=0.16))
    for k in range(4):
        z = z0 + 24 + k * 24
        out.append(box(x + 0.02, y + 0.02, w - 0.04, d - 0.04, 4, "#6B4526", z0=z))
        n = int((w - 0.4) / 0.32)
        for i in range(int((w - 0.4) / 0.32)):
            col = ["#48663C", "#7A2F22", "#8A6B3E", "#2F4E5E", "#6B3A55", "#B08A4A"][(k * 2 + i) % 6]
            alto_b = 15 + (i * 7 + k * 11) % 11
            bx0 = x + 0.16 + i * 0.32
            out.append(box(bx0, y + 0.06, 0.11, 0.18, alto_b, col, z0=z + 4))
            out.append(box(bx0 + 0.04, y + 0.10, 0.04, 0.06, 5, col, z0=z + 4 + alto_b))
            out.append(box(bx0 + 0.02, y + 0.04, 0.08, 0.01, 5, "#E8DCC0", z0=z + 8))
    return "".join(out)


def blackboard_svg(x, y, w=2.4, z0=20):
    out = [box(x, y, w, 0.12, 104, "#4A3320", z0=z0)]
    out.append(poly([iso(x + 0.07, y + 0.13, z0 + 98), iso(x + w - 0.07, y + 0.13, z0 + 98),
                     iso(x + w - 0.07, y + 0.13, z0 + 8), iso(x + 0.07, y + 0.13, z0 + 8)],
                    "#20301E"))
    for k, largo in enumerate((0.9, 1.3, 0.6)):
        a = iso(x + 0.25, y + 0.14, z0 + 78 - k * 22)
        out.append(f'<rect x="{a[0]:.0f}" y="{a[1]:.0f}" width="{largo * TW / 2:.0f}" height="3" '
                   f'fill="#D7CDB4" opacity=".7"/>')
    out.append(box(x + 0.08, y + 0.05, w - 0.16, 0.10, 3, "#6B4526", z0=z0 + 6))
    for i in range(3):
        out.append(box(x + 0.3 + i * 0.22, y + 0.06, 0.09, 0.05, 2, "#E8DCC0", z0=z0 + 9))
    return "".join(out)


def lectern_svg(x, y):
    out = [box(x, y, 0.5, 0.42, 34, "#4A2C1A")]
    out.append(box(x - 0.05, y + 0.02, 0.6, 0.36, 5, "#6B3A22", z0=34))
    out.append(box(x + 0.02, y + 0.05, 0.44, 0.26, 2, "#EDE3CC", z0=39))
    return "".join(out)


# ─────────────────────────── herramientas ────────────────────────
def tool_typewriter(x, y, z0=40):
    out = [box(x, y, 0.66, 0.5, 8, "#26221E", z0=z0)]
    out.append(box(x - 0.02, y - 0.02, 0.70, 0.54, 4, "#3A352E", z0=z0 + 8))
    out.append(box(x + 0.05, y + 0.04, 0.56, 0.28, 4, "#4A453E", z0=z0 + 12))
    for i in range(4):
        for k in range(3):
            out.append(box(x + 0.10 + i * 0.13, y + 0.08 + k * 0.08, 0.07, 0.05, 2,
                           "#D8CEC0", z0=z0 + 16))
    px, py = iso(x + 0.33, y + 0.02, z0 + 24)
    out.append(f'<rect x="{px - 13:.0f}" y="{py - 26:.0f}" width="26" height="26" fill="#F2EADA"/>')
    out.append(f'<rect x="{px - 13:.0f}" y="{py - 24:.0f}" width="26" height="1.4" fill="#B9AF9A"/>')
    out.append(f'<rect x="{px - 13:.0f}" y="{py - 19:.0f}" width="26" height="1.4" fill="#B9AF9A"/>')
    return "".join(out)


def tool_camera(x, y):
    cx, cy = iso(x, y, 0)
    out = []
    for dx in (-26, 0, 26):
        out.append(f'<path d="M{cx:.0f},{cy - 54:.0f} L{cx + dx:.0f},{cy:.0f}" '
                   f'stroke="#2B1D12" stroke-width="3.5"/>')
    out.append(f'<path d="M{cx - 10:.0f},{cy - 20:.0f} L{cx + 10:.0f},{cy - 20:.0f}" '
               f'stroke="#2B1D12" stroke-width="2"/>')
    out.append(f'<rect x="{cx - 26:.0f}" y="{cy - 76:.0f}" width="34" height="22" fill="#241F1A"/>')
    out.append(f'<path d="M{cx + 8:.0f},{cy - 70:.0f} L{cx + 24:.0f},{cy - 74:.0f} '
               f'L{cx + 24:.0f},{cy - 56:.0f} L{cx + 8:.0f},{cy - 60:.0f} Z" fill="#3A3128"/>')
    out.append(f'<circle cx="{cx + 26:.0f}" cy="{cy - 65:.0f}" r="8" fill="#14110D" '
               f'stroke="#C6A05B" stroke-width="2"/>')
    out.append(f'<rect x="{cx - 30:.0f}" y="{cy - 92:.0f}" width="20" height="14" rx="2" '
               f'fill="#D9D2C0"/>')
    out.append(f'<circle cx="{cx - 20:.0f}" cy="{cy - 85:.0f}" r="5" fill="#FFF6DC"/>')
    return "".join(out)


def tool_reels(x, y, z0=40):
    out = []
    for (dx, dy) in ((0.0, 0.0), (0.34, 0.06)):
        cx, cy = iso(x + dx, y + dy, z0 + 14)
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="13" fill="#2A2622"/>')
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="#4A443C"/>')
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="3" fill="#C6A05B"/>')
    out.append(box(x + 0.02, y + 0.3, 0.5, 0.16, 10, "#2A2622", z0=z0))
    out.append(box(x + 0.04, y + 0.33, 0.44, 0.03, 3, "#E8DCC0", z0=z0 + 7))
    return "".join(out)


def tool_newspaper(x, y, z0=26):
    out = [box(x, y, 0.52, 0.34, 2, "#EDE3CC", z0=z0)]
    for k in range(4):
        out.append(box(x + 0.05, y + 0.05 + k * 0.07, 0.42, 0.02, 1, "#9A917E", z0=z0 + 2))
    cx, cy = iso(x + 0.62, y + 0.28, z0 + 10)
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="none" stroke="#C6A05B" '
               f'stroke-width="2.5"/>')
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="#BFE0E8" opacity=".25"/>')
    out.append(f'<path d="M{cx + 6:.0f},{cy + 6:.0f} L{cx + 15:.0f},{cy + 15:.0f}" '
               f'stroke="#8A5A2A" stroke-width="3.5"/>')
    return "".join(out)


def tool_shaker(x, y, z0=60):
    out = [box(x, y, 0.20, 0.20, 20, "#B9BCC0", z0=z0),
           box(x + 0.05, y + 0.05, 0.10, 0.10, 6, "#9BA0A6", z0=z0 + 20),
           box(x + 0.07, y + 0.07, 0.06, 0.06, 4, "#C6A05B", z0=z0 + 26)]
    cx, cy = iso(x + 0.42, y + 0.12, z0)
    out.append(f'<path d="M{cx - 7:.0f},{cy - 14:.0f} L{cx + 7:.0f},{cy - 14:.0f} '
               f'L{cx + 4:.0f},{cy:.0f} L{cx - 4:.0f},{cy:.0f} Z" fill="#E8DCC0" opacity=".55"/>')
    out.append(f'<rect x="{cx - 1:.0f}" y="{cy - 22:.0f}" width="2" height="8" '
               f'fill="#E8DCC0" opacity=".6"/>')
    return "".join(out)


def tool_gramophone(x, y):
    out = [box(x, y, 0.7, 0.6, 26, "#5A3B22")]
    out.append(box(x + 0.05, y + 0.05, 0.6, 0.5, 3, "#7A4A2A", z0=26))
    cx, cy = iso(x + 0.35, y + 0.3, 34)
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="12" fill="#1E1A16"/>')
    out.append(f'<ellipse cx="{cx + 10:.0f}" cy="{cy - 12:.0f}" rx="11" ry="8" fill="#8A6B3E"/>')
    return "".join(out)


# ─────────────────────────── personajes ──────────────────────────
PAL = {
    "o": "#100C08", "k": "#14100A", "w": "#EFE6D2", "c": "#E8DCC0",
    "g": "#C6A05B", "s": "#E4B48A", "S": "#C08E62", "r": "#8E2B2B",
    "b": "#7A4A2A", "y": "#D9B25A", "n": "#2C3A4E", "v": "#3E5A34",
}


def _rects(capas, scale):
    out = []
    for (x0, y0, x1, y1, col) in capas:
        out.append(f'<rect x="{x0 * scale:.1f}" y="{y0 * scale:.1f}" '
                   f'width="{(x1 - x0) * scale:.1f}" height="{(y1 - y0) * scale:.1f}" '
                   f'fill="{col}"/>')
    return "".join(out)


def persona(scale=4.0, flip=False, hat="fedora", coat="#7A6440", coat_dark=None,
            shirt="#EFE6D2", trousers="#2E2A22", skin=PAL["s"],
            accent="#C6A05B", apron=None, beard=False, glasses=False,
            bowtie=False, long_coat=False, sleeves=False):
    """Un agente en pixel art de 14×26, con silueta propia según sombrero y ropa."""
    c = dict(o=PAL["o"], k=PAL["k"], w=shirt, s=skin, S=PAL["S"], g=accent,
             h=coat, H=coat_dark or shade(coat, 0.62), p=trousers, a=accent)
    capas = []

    def R(x0, y0, x1, y1, col):
        capas.append((x0, y0, x1, y1, c.get(col, col)))

    # cabeza
    R(4, 5, 10, 10, "o")
    R(5, 6, 9, 9, "s")
    R(5.2, 7, 6.2, 8, "k")
    R(7.8, 7, 8.8, 8, "k")
    if beard:
        R(5, 8.6, 9, 10, "H")
        R(6, 8, 8, 8.6, "s")
    else:
        R(6, 9, 8, 9.6, "S")
    if glasses:
        R(5, 7, 9, 7.6, "g")
        R(5, 7.4, 6, 8.4, "g")
        R(8, 7.4, 9, 8.4, "g")
        R(6.8, 7.4, 7.2, 7.8, "g")

    # sombrero
    if hat == "fedora":
        R(3, 3, 11, 5, "h"); R(3, 4.6, 11, 5.2, "H"); R(4.5, 1, 9.5, 4, "h")
        R(4.5, 3.2, 9.5, 4.2, "H")
    elif hat == "trench":
        R(1, 4, 13, 5.2, "o"); R(1.6, 4.4, 12.4, 5, "H")
        R(4, 0.6, 10, 4.4, "H"); R(4, 3.4, 10, 4.4, "o")
    elif hat == "beret":
        R(3.4, 2.6, 10.6, 4.6, "v"); R(3.8, 4.2, 10.2, 5, "H")
        R(6.6, 1.4, 7.6, 2.8, "v")
    elif hat == "cap":
        R(3.6, 2.4, 10.4, 4.2, "H"); R(4, 4.4, 9, 5, "H")
        R(9, 4.2, 12.4, 5, "o")
    elif hat == "hair":
        R(4, 2.8, 10, 5, "H"); R(3.6, 4.4, 10.4, 5.2, "H")
    else:
        R(4.4, 3.4, 9.6, 5, "H")

    # cuello y torso
    R(6, 10, 8, 11.4, "S")
    largo = 22 if long_coat else 20
    R(4, 11, 10, largo, "o")
    R(4.6, 11.6, 9.4, largo - 0.6, "h")
    if bowtie:
        R(6.4, 11.6, 7.6, 12.6, "w")
        R(5.2, 12, 6.4, 13, "a")
        R(7.6, 12, 8.8, 13, "a")
        R(6.6, 12.2, 7.4, 13.2, "a")
    else:
        R(6.2, 11.6, 7.8, 13.4, "w")
        R(6.2, 13.2, 7.8, 15, "a")
        R(6.8, 15, 7.2, 16.4, "a")
    if apron:
        R(4.2, 13, 9.8, largo - 1.4, apron)
        R(4.2, 11.8, 5.2, 13, apron)
        R(8.8, 11.8, 9.8, 13, apron)
    R(5, 13, 5.8, 13.8, "H")
    R(5, 16, 5.8, 16.8, "H")

    # brazos
    if sleeves:
        R(2.6, 12, 4, 17, "h"); R(10, 12, 11.4, 17, "h")
        R(2.8, 17, 3.8, 19.4, "s"); R(10.2, 17, 11.2, 19.4, "s")
    else:
        R(2.6, 12, 4, 19, "h"); R(10, 12, 11.4, 19, "h")
        R(2.8, 19, 3.8, 20.4, "s"); R(10.2, 19, 11.2, 20.4, "s")

    # piernas y zapatos
    R(4.4, largo, 6.4, 24, "p"); R(7.6, largo, 9.6, 24, "p")
    R(4.2, 24, 6.6, 25.6, "k"); R(7.4, 24, 9.8, 25.6, "k")

    cuerpo = _rects(capas, scale)
    w, h = 14 * scale, 26 * scale
    tx = f"translate({-w / 2:.0f},{-h:.0f})"
    if flip:
        tx = f"translate({w / 2:.0f},{-h:.0f}) scale(-1,1)"
    return f'<g transform="{tx}">{cuerpo}</g>'


# ─────────────────────────── agentes ─────────────────────────────
AGENTS = [
    dict(id="investigador", nombre="EL INVESTIGADOR", x=3.20, y=3.05, flip=False,
         papel="Busca en la carta, en la historia del local y en lo que se dijo de él.",
         detalle="PISTAS",
         p=dict(hat="trench", coat="#7A6440", coat_dark="#4E3E24", trousers="#2E2A22",
                accent="#8E2B2B", long_coat=True)),
    dict(id="bartender", nombre="EL BARTENDER", x=5.05, y=1.05, flip=False,
         papel="Prepara el cóctel y se lo pasa al ilustrador para que lo fotografíe.",
         detalle="COCTELERA",
         p=dict(hat="hair", coat="#7A2B2B", coat_dark="#4A1414", trousers="#1A1510",
                accent="#C6A05B", apron="#EDE3CC", bowtie=True, sleeves=True)),
    dict(id="redactor", nombre="EL REDACTOR", x=9.55, y=4.62, flip=False,
         papel="Escribe los textos de cada slide y el pie bilingüe.",
         detalle="MÁQUINA",
         p=dict(hat="fedora", coat="#39414A", coat_dark="#232A32", trousers="#231E18",
                accent="#8E2B2B")),
    dict(id="ilustrador", nombre="EL ILUSTRADOR", x=4.45, y=6.55, flip=False,
         papel="Hace las fotos del cóctel con la luz de tungsteno del local.",
         detalle="CÁMARA",
         p=dict(hat="beret", coat="#6B5A32", coat_dark="#3E3418", trousers="#2A2418",
                accent="#8E2B2B")),
    dict(id="montador", nombre="EL MONTADOR", x=12.95, y=4.70, flip=False,
         papel="Monta los slides, la tipografía y el ZIP.",
         detalle="CARRETES",
         p=dict(hat="cap", coat="#41304A", coat_dark="#281D30", trousers="#241C1A",
                accent="#C6A05B", apron="#3A352E")),
    dict(id="profesor", nombre="EL PROFESOR", x=14.05, y=1.55, flip=False,
         papel="Corrige el carrusel y le pone nota sobre 10.",
         detalle="PIZARRA",
         p=dict(hat="cap", coat="#4A4438", coat_dark="#2C2820", trousers="#2A2620",
                accent="#8E2B2B", bowtie=True, beard=True, glasses=True)),
]

PROPS = {
    "investigador": lambda x, y: tool_newspaper(x + 0.15, y + 0.42, z0=26),
    "bartender": lambda x, y: tool_shaker(x + 0.55, y + 0.55),
    "redactor": lambda x, y: tool_typewriter(x - 0.30, y + 0.45),
    "ilustrador": lambda x, y: tool_camera(x + 0.95, y + 0.30),
    "montador": lambda x, y: tool_reels(x - 0.35, y + 0.40),
    "profesor": lambda x, y: "",
}


def agents_svg():
    drawn, anclas = [], []
    for a in AGENTS:
        sx, sy = iso(a["x"], a["y"], 0)
        drawn.append(
            f'<g class="agente" data-id="{a["id"]}" transform="translate({sx:.0f},{sy:.0f})">'
            f'<g class="cuerpo">'
            f'<ellipse cx="0" cy="0" rx="19" ry="9" fill="#000" opacity=".42"/>'
            f'{persona(4.0, a["flip"], **a["p"])}</g>'
            f'<g class="aura"><ellipse cx="0" cy="-40" rx="36" ry="52" fill="#F0B45A" opacity="0"/></g>'
            f'</g>'
        )
        drawn.append(PROPS[a["id"]](a["x"], a["y"]))
        anclas.append(dict(id=a["id"], sx=round(sx), sy=round(sy, 1),
                           nombre=a["nombre"], papel=a["papel"], detalle=a["detalle"]))
    return "".join(drawn), anclas


# ─────────────────────────── sala ───────────────────────────────
def floor_svg() -> str:
    out = []
    for i in range(NW):
        for j in range(ND):
            a, b = iso(i, j), iso(i + 1, j)
            c, d = iso(i + 1, j + 1), iso(i, j + 1)
            out.append(poly([a, b, c, d], "#342619" if (i + j) % 2 == 0 else "#2C1F15"))
    return "".join(out)


def walls_svg() -> str:
    out = []
    a, b = iso(0, 0, WALL_H), iso(NW, 0, WALL_H)
    c, d = iso(NW, 0, 0), iso(0, 0, 0)
    out.append(poly([a, b, c, d], "#3C2024"))
    for i in range(NW * 2):
        for k in range(6):
            cx, cy = iso(i / 2, 0, 26 + k * 34)
            out.append(poly([(cx, cy - 9), (cx + 13, cy), (cx, cy + 9), (cx - 13, cy)],
                            "#4A272B", opacity=0.55))
    out.append(poly([iso(0, 0, 70), iso(NW, 0, 70), iso(NW, 0, 0), iso(0, 0, 0)], "#3E221C"))
    out.append(poly([iso(0, 0, 73), iso(NW, 0, 73), iso(NW, 0, 68), iso(0, 0, 68)], "#8A6B3E"))

    a, b = iso(0, 0, WALL_H), iso(0, ND, WALL_H)
    c, d = iso(0, ND, 0), iso(0, 0, 0)
    out.append(poly([a, b, c, d], "#341B1E"))
    for j in range(ND * 2):
        for k in range(6):
            cx, cy = iso(0, j / 2, 26 + k * 34)
            out.append(poly([(cx, cy - 9), (cx + 13, cy), (cx, cy + 9), (cx - 13, cy)],
                            "#421F22", opacity=0.5))
    out.append(poly([iso(0, 0, 70), iso(0, ND, 70), iso(0, ND, 0), iso(0, 0, 0)], "#36120F"))
    out.append(poly([iso(0, 0, 73), iso(0, ND, 73), iso(0, ND, 68), iso(0, 0, 68)], "#8A6B3E"))
    return "".join(out)


def despacho_svg() -> str:
    """Tabique con puerta, suelo de tabla y rótulo: el despacho del profesor."""
    px, y0, y1 = 12.55, 0.0, 3.55
    out = []
    a, b = iso(px, y0), iso(NW, y0)
    c, d = iso(NW, y1), iso(px, y1)
    out.append(poly([a, b, c, d], "#3A2A1C"))
    for i in range(5):
        t = (i + 1) / 6
        p1 = iso(px, y0 + (y1 - y0) * t)
        p2 = iso(NW, y0 + (y1 - y0) * t)
        out.append(f'<path d="M{p1[0]:.0f},{p1[1]:.0f} L{p2[0]:.0f},{p2[1]:.0f}" '
                   f'stroke="#2A1E14" stroke-width="1.4" opacity=".8"/>')

    for (ya, yb) in ((y0, 1.15), (2.35, y1)):
        out.append(box(px, ya, 0.22, yb - ya, 150, "#4A2A20"))
        out.append(poly([iso(px, ya, 150), iso(px + 0.22, ya, 150),
                         iso(px + 0.22, ya, 144), iso(px, ya, 144)], "#8A6B3E"))
    out.append(box(px, 1.15, 0.22, 1.2, 44, "#4A2A20", z0=106))
    out.append(box(px + 0.06, 2.28, 0.10, 0.92, 104, "#6B3A22", z0=0))
    kx, ky = iso(px + 0.09, 2.35, 52)
    out.append(f'<circle cx="{kx:.0f}" cy="{ky:.0f}" r="3" fill="#C6A05B"/>')
    tx, ty = iso(px + 0.02, 1.75, 118)
    out.append(f'<g transform="translate({tx:.0f},{ty:.0f}) skewY(-26.565)">'
               f'<rect x="-44" y="-13" width="88" height="18" fill="#1B120C" '
               f'stroke="#8A6B3E" stroke-width="1"/>'
               f'<text x="0" y="1" text-anchor="middle" font-family="Georgia,serif" font-size="11" '
               f'letter-spacing="2" fill="#D9B25A">DESPACHO</text></g>')
    return "".join(out)


def neons_svg() -> str:
    x0, y0 = iso(9.6, 0, 172)
    return (
        f'<g transform="translate({x0:.0f},{y0:.0f}) skewY(26.565)" filter="url(#neonGlow)">'
        f'<text x="0" y="0" font-family="Georgia,serif" font-size="24" letter-spacing="3" '
        f'fill="#FF5A46">CLANDESTINO</text>'
        f'<text x="4" y="22" font-family="Georgia,serif" font-size="12" letter-spacing="7" '
        f'fill="#E9B96E">1920 · SALAMANCA</text></g>'
    )


def secret_door_svg() -> str:
    x = 6.0
    out = [box(x, 0.05, 1.9, 0.30, 150, "#4A2E1E")]
    for k in range(4):
        z = 26 + k * 32
        out.append(box(x + 0.05, 0.02, 1.8, 0.06, 4, "#6B4526", z0=z))
        for n in range(5):
            out.append(box(x + 0.15 + n * 0.33, 0.05, 0.10, 0.10, 16 + (n % 3) * 5,
                           "#5C7A4A" if n % 2 else "#7A3B2E", z0=z + 4))
    hx, hy = iso(x + 1.75, 0.06, 96)
    out.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="4" fill="#C6A05B"/>')
    return "".join(out)


def bar_svg() -> str:
    bx, by, bw, bd = 1.4, 1.55, 8.6, 1.15
    out = [box(1.9, 0.10, 7.6, 0.36, 84, "#4A2E1E"),
           shelf_bar_svg(1.9, 0.10, 7.6, alto=104, z0=84)]   # va detrás: primero
    for i in range(9):
        out.append(box(2.05 + i * 0.8, 0.44, 0.7, 0.02, 52, "#5A3822", z0=16))
    out.append(box(bx, by, bw, bd, 52, "#6B3A22"))
    for i in range(int(bw / 0.34)):
        out.append(box(bx + 0.08 + i * 0.34, by + bd - 0.02, 0.20, 0.04, 44, "#5A2E1A", z0=4))
    out.append(box(bx - 0.06, by - 0.06, bw + 0.12, bd + 0.12, 8, "#7A4629", z0=52,
                   top="#A8643A", right="#57301C"))
    out.append(poly([iso(bx - 0.06, by + bd + 0.06, 61), iso(bx + bw + 0.06, by + bd + 0.06, 61),
                     iso(bx + bw + 0.06, by + bd + 0.06, 58), iso(bx - 0.06, by + bd + 0.06, 58)],
                    "#C6A05B"))
    r0, r1 = iso(bx + 0.2, by + bd + 0.32, 10), iso(bx + bw - 0.2, by + bd + 0.32, 10)
    out.append(f'<path d="M{r0[0]:.0f},{r0[1]:.0f} L{r1[0]:.0f},{r1[1]:.0f}" stroke="#D8B26A" '
               f'stroke-width="6" stroke-linecap="round"/>')
    for t in (0.03, 0.5, 0.97):
        px, py = iso(bx + 0.2 + (bw - 0.4) * t, by + bd + 0.32, 0)
        out.append(f'<path d="M{px:.0f},{py:.0f} L{px:.0f},{py - 12:.0f}" stroke="#8A6B3E" '
                   f'stroke-width="4"/>')
    # posavasos y copas sobre la barra
    for i in range(4):
        cxp, cyp = iso(bx + 0.8 + i * 1.4, by + 0.75, 60)
        out.append(f'<ellipse cx="{cxp:.0f}" cy="{cyp:.0f}" rx="9" ry="4.5" fill="#E8DCC0" opacity=".8"/>')
        out.append(f'<path d="M{cxp - 5:.0f},{cyp - 6:.0f} L{cxp + 5:.0f},{cyp - 6:.0f} '
                   f'L{cxp + 3:.0f},{cyp - 20:.0f} L{cxp - 3:.0f},{cyp - 20:.0f} Z" '
                   f'fill="#DFE8EA" opacity=".45"/>')
    return "".join(out)


def lamp_svg(x, y, z=196) -> str:
    cx, cy = iso(x, y, z)
    gx, gy = iso(x, y, 0)
    return (
        f'<path d="M{cx:.0f},{cy - 62:.0f} L{cx:.0f},{cy - 14:.0f}" stroke="#2B1D12" stroke-width="2"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy - 10:.0f}" rx="17" ry="9" fill="#E8B04F"/>'
        f'<path d="M{cx - 17:.0f},{cy - 10:.0f} Q{cx:.0f},{cy + 6:.0f} {cx + 17:.0f},{cy - 10:.0f} Z" '
        f'fill="#F0C56A"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy + 1:.0f}" rx="7" ry="3.4" fill="#FFF3D0"/>'
        f'<ellipse cx="{gx:.0f}" cy="{gy:.0f}" rx="195" ry="96" fill="url(#lampPool)" opacity=".45"/>'
    )


def frame_svg() -> str:
    out = []
    for (y0, alto, ancho) in ((3.6, 54, 0.06), (7.4, 44, 0.06)):
        a, b = iso(0.02, y0, 118), iso(0.02, y0 + ancho, 118)
        c, d = iso(0.02, y0 + ancho, 118 - alto), iso(0.02, y0, 118 - alto)
        out.append(poly([a, b, c, d], "#8A6B3E"))
        a, b = iso(0.03, y0 + ancho * 0.12, 114), iso(0.03, y0 + ancho * 0.88, 114)
        c, d = iso(0.03, y0 + ancho * 0.88, 114 - alto * 0.82), iso(0.03, y0 + ancho * 0.12,
                                                                   114 - alto * 0.82)
        out.append(poly([a, b, c, d], "#2B2A22"))
    return "".join(out)


def rug_svg() -> str:
    a, b = iso(4.4, 5.2), iso(9.6, 5.2)
    c, d = iso(9.6, 9.4), iso(4.4, 9.4)
    return (poly([a, b, c, d], "#3A1418", opacity=0.85)
            + poly([iso(4.7, 5.5), iso(9.3, 5.5), iso(9.3, 9.1), iso(4.7, 9.1)],
                   "#4A1A1E", opacity=0.8)
            + poly([iso(5.1, 5.9), iso(8.9, 5.9), iso(8.9, 8.7), iso(5.1, 8.7)],
                   "#571F24", opacity=0.5))


def scene_svg():
    objs = [(0, floor_svg()), (0, rug_svg()), (0.1, despacho_svg())]
    agents_markup, anclas = agents_svg()

    objs.append((room_depth(1.4, 1.55), bar_svg()))
    objs.append((room_depth(6.0, 0.3), secret_door_svg()))
    objs.append((room_depth(2.6, 3.6), stool_svg(2.4, 2.85) + stool_svg(3.9, 2.85)
                 + stool_svg(5.4, 2.85)))
    objs.append((room_depth(3.5, 3.35), table_svg(3.5, 3.45, tablero="#E8DCC0")
                 + chair_svg(4.15, 3.95) + chair_svg(2.8, 3.95)))
    objs.append((room_depth(8.6, 5.2), desk_svg(8.6, 5.2) + chair_svg(9.6, 6.15)))
    objs.append((room_depth(12.0, 5.2), desk_svg(12.0, 5.2) + chair_svg(13.0, 6.15)))
    objs.append((room_depth(15.1, 4.7), box(15.1, 4.7, 0.7, 0.7, 96, "#3E3A36")
                 + box(15.15, 4.75, 0.6, 0.05, 20, "#4E4A44", z0=20)
                 + box(15.15, 4.75, 0.6, 0.05, 20, "#4E4A44", z0=48)))
    objs.append((room_depth(2.2, 8.9), box(2.2, 8.9, 0.8, 0.8, 52, "#5A3B22")
                 + box(2.18, 8.88, 0.84, 0.84, 4, "#3A3A38", z0=14)
                 + box(2.18, 8.88, 0.84, 0.84, 4, "#3A3A38", z0=40)))
    objs.append((room_depth(7.4, 6.9), table_svg(7.7, 7.3, 0.58) + chair_svg(7.0, 7.9)
                 + chair_svg(8.4, 7.9)))
    objs.append((room_depth(10.6, 8.6), table_svg(10.9, 8.9, 0.58) + chair_svg(10.2, 9.5)))
    objs.append((room_depth(10.2, 3.2), tool_gramophone(10.4, 3.4)))
    objs.append((room_depth(13.2, 0.15), blackboard_svg(13.3, 0.12, 2.2, z0=34)))
    objs.append((room_depth(13.4, 2.6), lectern_svg(13.5, 2.65)))
    objs.append((0.05, frame_svg()))
    objs.append((room_depth(99, 99), agents_markup))

    objs.sort(key=lambda t: t[0])
    cuerpo = "".join(s for _, s in objs)
    luces = (lamp_svg(3.0, 2.2) + lamp_svg(6.2, 3.6) + lamp_svg(9.6, 3.2)
             + lamp_svg(13.0, 3.4) + lamp_svg(4.9, 8.2) + lamp_svg(14.2, 1.0))
    return cuerpo, anclas, luces


# ─────────────────────────── página ─────────────────────────────
def build() -> None:
    cuerpo, anchors, luces = scene_svg()

    etiquetas = "".join(
        f'<div class="et" data-id="{a["id"]}" '
        f'data-x="{(a["sx"] - X0) / VIEW_W * 100:.2f}" '
        f'data-y="{(a["sy"] - Y0 - (156 if i % 2 == 0 else 200)) / VIEW_H * 100:.2f}" '
        f'style="left:{(a["sx"] - X0) / VIEW_W * 100:.2f}%; '
        f'top:{(a["sy"] - Y0 - (156 if i % 2 == 0 else 200)) / VIEW_H * 100:.2f}%">'
        f'<span class="nom">{a["nombre"]}</span>'
        f'<span class="estado">esperando</span></div>'
        for i, a in enumerate(anchors)
    )

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>La sala de agentes · Clandestino 1920</title>
<style>
  *{{box-sizing:border-box}}
  html,body{{margin:0;height:100%;overflow:hidden;
    background:radial-gradient(ellipse at 46% 52%,#241608 0%,#120C07 45%,#070504 100%);
    font-family:Georgia,'Times New Roman',serif;color:#EFE6D2}}
  #esc{{position:absolute;inset:0;display:grid;place-items:center}}
  #lienzo{{position:relative;
    width:min(100vw,calc(100vh * {VIEW_W / VIEW_H:.4f}));
    height:min(100vh,calc(100vw / {VIEW_W / VIEW_H:.4f}))}}
  svg{{width:100%;height:100%;display:block}}

  .et{{position:absolute;transform:translate(-50%,-100%);text-align:center;
    pointer-events:none;transition:opacity .25s;z-index:5}}
  .et .nom{{display:inline-block;font-size:9.5px;letter-spacing:1.1px;color:#E9DFC6;
    white-space:nowrap;background:rgba(8,10,8,.72);border:1px solid rgba(198,160,91,.45);
    border-radius:9px;padding:2px 7px}}
  .et .estado{{display:none;margin-top:3px;font-size:10px;letter-spacing:1.4px;
    color:#F0B45A;text-shadow:0 0 10px #000}}
  .et.activa .nom{{color:#FFD98A;border-color:#F0B45A}}
  .et.activa .estado{{display:block;animation:parp 1.1s infinite}}
  .et.activa .estado::before{{content:'▸ '}}
  @keyframes parp{{50%{{opacity:.35}}}}

  .agente .cuerpo{{animation:resp 3.2s ease-in-out infinite;transform-origin:bottom center}}
  @keyframes resp{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-1.6px)}}}}
  .agente.activa .cuerpo{{animation:trabaja .42s steps(2,end) infinite}}
  @keyframes trabaja{{0%{{transform:translateY(0)}}50%{{transform:translateY(-2.6px)}}100%{{transform:translateY(0)}}}}
  .agente.activa .aura ellipse{{opacity:.16;animation:aura 1.6s ease-in-out infinite}}
  @keyframes aura{{0%,100%{{opacity:.10}}50%{{opacity:.26}}}}
  .agente{{transition:filter .3s}}
  .agente.activa{{filter:drop-shadow(0 0 10px #F0B45A)}}

  #burbuja{{position:absolute;max-width:320px;padding:10px 14px;background:rgba(12,22,14,.94);
    border:2px solid #6E8A5A;border-radius:10px;font-family:Consolas,monospace;font-size:11.5px;
    line-height:1.45;color:#DFF0D2;opacity:0;transition:opacity .25s,transform .25s;
    transform:translate(-50%,6px);pointer-events:none;z-index:9;
    box-shadow:0 10px 26px rgba(0,0,0,.65)}}
  #burbuja.on{{opacity:1;transform:translate(-50%,0)}}
  #burbuja .cab{{color:#F0B45A;font-size:10.5px;letter-spacing:.6px;margin-bottom:4px}}
  #burbuja .puntos::after{{content:'▋';animation:cur .9s steps(2) infinite;color:#8FBF6E}}
  @keyframes cur{{50%{{opacity:0}}}}

  .hud{{position:absolute;background:rgba(10,14,10,.86);border:2px solid #4E5C44;
    border-radius:6px;padding:12px 16px;font-family:Consolas,monospace;z-index:8;
    box-shadow:0 10px 30px rgba(0,0,0,.6)}}
  #hud{{left:26px;top:24px;min-width:250px}}
  #hud h1{{margin:0 0 8px;font-size:12.5px;letter-spacing:3px;color:#F0B45A;font-weight:normal}}
  #hud .lin{{font-size:11px;color:#BFD3AE;letter-spacing:.5px;margin:3px 0}}
  #hud .lin b{{color:#EFE6D2;font-weight:normal}}
  #tablero{{right:26px;bottom:26px;min-width:222px}}
  #tablero .t{{font-size:10.5px;letter-spacing:2px;color:#8FBF6E;margin-bottom:8px}}
  #tablero .k{{display:flex;justify-content:space-between;font-size:11.5px;margin:4px 0;
    color:#BFD3AE;letter-spacing:.5px}}
  #tablero .k b{{color:#F0B45A;font-weight:normal}}
  #placa{{left:26px;bottom:26px;max-width:320px;border-color:#5A4A32}}
  #placa b{{display:block;font-size:11.5px;letter-spacing:2px;color:#E9B96E;margin-bottom:6px}}
  #placa span{{font-size:11px;color:#CBBFA0;line-height:1.5}}

  #controles{{position:absolute;right:26px;top:24px;display:flex;gap:8px;z-index:10}}
  button{{font-family:Consolas,monospace;font-size:11px;letter-spacing:1px;
    background:rgba(16,22,16,.9);color:#DFF0D2;border:1.5px solid #56684A;
    border-radius:5px;padding:8px 13px;cursor:pointer;transition:.15s}}
  button:hover{{border-color:#F0B45A;color:#FFD98A}}

  #ambiente{{position:absolute;inset:0;pointer-events:none;z-index:6;
    background:radial-gradient(ellipse at 50% 44%,rgba(240,180,90,.14),transparent 64%),
               radial-gradient(ellipse at 50% 50%,transparent 50%,rgba(0,0,0,.58) 100%)}}
</style>
</head>
<body>
<div id="esc"><div id="lienzo">
  <svg viewBox="{X0:.0f} {Y0:.0f} {VIEW_W:.0f} {VIEW_H:.0f}" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <radialGradient id="lampPool">
        <stop offset="0%" stop-color="#FFC978" stop-opacity=".55"/>
        <stop offset="60%" stop-color="#F0A64A" stop-opacity=".16"/>
        <stop offset="100%" stop-color="#F0A64A" stop-opacity="0"/>
      </radialGradient>
      <filter id="neonGlow" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur stdDeviation="4" result="b"/>
        <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    {walls_svg()}
    {cuerpo}
    {luces}
    {neons_svg()}
  </svg>

  {etiquetas}
  <div id="burbuja"><div class="cab" id="b-cab"></div><div id="b-txt" class="puntos"></div></div>

  <div class="hud" id="hud">
    <h1>CLANDESTINO 1920 · SALA DE AGENTES</h1>
    <div class="lin">Estado: <b id="h-estado">en espera</b></div>
    <div class="lin">Encargo: <b id="h-tema">—</b></div>
    <div class="lin">Turno de: <b id="h-agente">nadie</b></div>
  </div>

  <div id="controles">
    <button data-sim="1">▶ Simular turno</button>
    <button data-todo="1">⑥ Todos a la vez</button>
    <button onclick="location.href='/'">← Volver al panel</button>
  </div>

  <div class="hud" id="placa">
    <b id="p-nombre">LA SALA</b>
    <span id="p-texto">Seis agentes esperando el encargo. Pulsa «Simular turno» o genera un carrusel desde el panel.</span>
  </div>

  <div class="hud" id="tablero">
    <div class="t">TABLERO DE CONTROL</div>
    <div class="k"><span>AGENTES ACTIVOS</span><b id="t-activos">0</b></div>
    <div class="k"><span>ENCARGOS</span><b id="t-encargos">0</b></div>
    <div class="k"><span>ESTADO</span><b id="t-estado">EN ESPERA</b></div>
  </div>

  <div id="ambiente"></div>
</div></div>

<script>
const AG = {{
  investigador: {{nombre:'EL INVESTIGADOR', papel:'Busca en la carta, en la historia del local y en el estilo de la casa.'}},
  bartender:    {{nombre:'EL BARTENDER',    papel:'Prepara el cóctel y se lo pasa al ilustrador para que lo fotografíe.'}},
  redactor:     {{nombre:'EL REDACTOR',     papel:'Escribe los textos de cada slide y el pie bilingüe.'}},
  ilustrador:   {{nombre:'EL ILUSTRADOR',   papel:'Hace las fotos del cóctel con la luz de tungsteno del local.'}},
  montador:     {{nombre:'EL MONTADOR',     papel:'Monta los slides, la tipografía, el ZIP y el pie de foto.'}},
  profesor:     {{nombre:'EL PROFESOR',     papel:'Revisa el carrusel en su despacho y le pone nota sobre 10.'}}
}};
const ETAPA = {{research:'investigador', writing:'redactor', bartender:'bartender',
  images:'ilustrador', layout:'montador', export:'montador', review:'profesor', done:null}};

const $ = id => document.getElementById(id);
let activo = null, encargos = 0, temporizador = null, ultimoEvento = -1;

function ficha(id, texto, estado) {{
  const a = AG[id];
  $('p-nombre').textContent = a ? a.nombre : 'LA SALA';
  $('p-texto').textContent = texto || (a ? a.papel : '');
  if (estado) $('t-estado').textContent = estado;
}}

function activar(id, mensaje, estado) {{
  document.querySelectorAll('.agente').forEach(g => g.classList.toggle('activa', g.dataset.id === id));
  document.querySelectorAll('.et').forEach(e => {{
    const on = e.dataset.id === id;
    e.classList.toggle('activa', on);
    e.querySelector('.estado').textContent = on ? (estado || 'trabajando') : 'esperando';
  }});
  activo = id;
  $('h-agente').textContent = id ? AG[id].nombre : 'nadie';
  $('t-activos').textContent = id ? 1 : 0;

  const b = $('burbuja');
  if (id) {{
    const a = AG[id];
    const sx = document.querySelector(`.et[data-id="${{id}}"]`);
    const px = Math.min(parseFloat(sx.dataset.x) + 11, 68);
    const py = Math.max(parseFloat(sx.dataset.y) - 4, 17);
    b.style.left = px + '%';
    b.style.top  = py + '%';
    $('b-cab').textContent = a.nombre;
    $('b-txt').textContent = mensaje || a.papel;
    b.classList.add('on');
  }} else {{
    b.classList.remove('on');
  }}
  ficha(id, mensaje, estado);
}}

async function sondeo() {{
  try {{
    const r = await fetch('/api/ultimo', {{cache:'no-store'}});
    const d = await r.json();
    if (d.job && d.tema) $('h-tema').textContent = d.tema;
    if (d.job && d.status === 'ok' && ultimoEvento < 0) {{
      $('h-estado').textContent = 'último encargo entregado';
      $('t-estado').textContent = 'COMPLETADO';
    }}
    if (d.status === 'running') {{
      $('h-estado').textContent = 'trabajando';
      $('t-estado').textContent = 'OPERATIVO';
      const evs = d.events || [];
      for (let i = ultimoEvento + 1; i < evs.length; i++) {{
        const ev = evs[i];
        if (ev.stage && ETAPA[ev.stage] !== undefined) {{
          activar(ETAPA[ev.stage], ev.msg, 'trabajando');
        }}
      }}
      ultimoEvento = evs.length - 1;
    }} else if (d.status === 'ok' && ultimoEvento >= 0) {{
      activar(null);
      $('h-estado').textContent = 'encargo entregado';
      $('t-estado').textContent = 'COMPLETADO';
      encargos++; $('t-encargos').textContent = encargos;
      ultimoEvento = -1;
    }} else if (d.status === 'error' && ultimoEvento >= 0) {{
      activar(null); $('h-estado').textContent = 'error'; $('t-estado').textContent = 'ERROR';
      ultimoEvento = -1;
    }}
  }} catch (e) {{}}
}}

const GUION = [
  ['investigador', 'Revisando la carta… el Mojito de fresa y maracuyá, 7,50 €.', 'buscando pistas', 3200],
  ['bartender',    'Ron blanco, lima, hierbabuena y puré de maracuyá. Listo, para el ilustrador.', 'preparando', 3200],
  ['ilustrador',   'Tres fotos: el cóctel, el detalle del vaso y la barra. Flash.', 'afotando', 3300],
  ['redactor',     'Titular, dos frases y el pie en español y en inglés.', 'escribiendo', 3000],
  ['montador',     'Texto encima, numeración y el ZIP empaquetado.', 'montando', 3000],
  ['profesor',     'Nota: 8,5/10. La voz está, el gancho también. Aprobado.', 'corrigiendo', 3400],
];
function simular() {{
  clearTimeout(temporizador);
  $('h-estado').textContent = 'simulación';
  let i = 0;
  (function paso() {{
    if (i >= GUION.length) {{
      activar(null); $('h-estado').textContent = 'en espera'; $('t-estado').textContent = 'EN ESPERA';
      return;
    }}
    const [id, txt, est, ms] = GUION[i++];
    activar(id, txt, est);
    temporizador = setTimeout(paso, ms);
  }})();
}}

document.querySelector('[data-sim]').onclick = simular;
document.querySelector('[data-todo]').onclick = () => {{
  clearTimeout(temporizador);
  document.querySelectorAll('.agente').forEach(g => g.classList.add('activa'));
  document.querySelectorAll('.et').forEach(e => e.classList.add('activa'));
  activar('investigador', 'Todos a la vez: el encargo completo en un turno.', 'en marcha');
  document.querySelectorAll('.agente').forEach(g => g.classList.add('activa'));
  $('t-activos').textContent = 6;
  setTimeout(() => {{
    document.querySelectorAll('.agente').forEach(g => g.classList.remove('activa'));
    activar(null);
    $('t-activos').textContent = 0;
  }}, 6000);
}};

document.addEventListener('keydown', e => {{
  const mapa = ['investigador','bartender','redactor','ilustrador','montador','profesor'];
  if (e.key >= '1' && e.key <= '6') {{
    const id = mapa[+e.key - 1];
    activar(id, AG[id].papel, 'trabajando');
  }}
  if (e.key.toLowerCase() === 's') simular();
  if (e.key === 'Escape') location.href = '/';
}});

sondeo();
setInterval(sondeo, 1200);
if (location.search.includes('sim')) setTimeout(simular, 500);

// dentro del panel (modo «live»): fuera botones y cartel, que ya están abajo
if (location.search.includes('live')) {{
  $('controles').style.display = 'none';
  $('placa').style.display = 'none';
  $('tablero').style.bottom = '86px';
}}
</script>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"✅ {OUT}  ({len(html) / 1024:.0f} KB)  ·  {len(anchors)} agentes")


if __name__ == "__main__":
    build()
