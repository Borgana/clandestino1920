#!/usr/bin/env python3
"""
agentes_build.py — Genera templates/agentes.html

La «sala de agentes»: un speakeasy de 1920 en isométrico (SVG puro, sin imágenes
externas) con seis agentes trabajando. La escena escucha los eventos del panel
(/api/ultimo) y representa el turno de cada agente con su tiempo (7 s), aunque el
trabajo real vaya a otro ritmo.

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


def depth(x, y):
    """Profundidad de dibujo: manda la Y (lo que está más adelante tapa)."""
    return y + x * 0.001


# ─────────────────────────── muebles ─────────────────────────────
def desk_svg(x, y, w=1.9, d=0.95, color="#6B3A22"):
    out = []
    alto = 40
    for (px, py) in ((x + 0.08, y + 0.08), (x + w - 0.16, y + 0.08),
                     (x + 0.08, y + d - 0.16), (x + w - 0.16, y + d - 0.16)):
        out.append(box(px, py, 0.09, 0.09, alto - 6, shade(color, 0.55)))
    out.append(box(x + w - 0.52, y + 0.12, 0.44, d - 0.24, alto - 8, shade(color, 0.8)))
    for k in range(3):
        out.append(box(x + w - 0.47, y + 0.16, 0.34, 0.05, 7, "#B9914F", z0=6 + k * 10))
    out.append(box(x, y, w, d, 7, color, z0=alto - 7, top=shade(color, 1.35),
                   right=shade(color, 0.7)))
    out.append(box(x + 0.14, y + 0.14, w - 0.85, d - 0.3, 1.5, "#2E4A34", z0=alto))
    return "".join(out)


def chair_svg(x, y, color="#4A2C1A"):
    out = []
    for (px, py) in ((x + 0.04, y + 0.04), (x + 0.34, y + 0.04),
                     (x + 0.04, y + 0.34), (x + 0.34, y + 0.34)):
        out.append(box(px, py, 0.06, 0.06, 20, shade(color, 0.6)))
    out.append(box(x, y, 0.44, 0.44, 5, color, z0=20, top=shade(color, 1.25)))
    out.append(box(x + 0.02, y + 0.02, 0.40, 0.07, 26, shade(color, 0.9), z0=24))
    out.append(box(x + 0.06, y + 0.03, 0.32, 0.05, 20, "#5C1F24", z0=27))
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


def table_svg(x, y, r=0.62, color="#6B3A22", tablero=None, z0=0.0):
    out = [box(x - 0.07, y - 0.07, 0.14, 0.14, 6, "#3E2415", z0=z0)]
    out.append(box(x - 0.04, y - 0.04, 0.08, 0.08, 20, shade(color, 0.6), z0=z0))
    cx, cy = iso(x, y, z0 + 26)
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
    out.append(poly([iso(x + 0.05, y + d + 0.01, z0 + alto - 6),
                     iso(x + w - 0.05, y + d + 0.01, z0 + alto - 6),
                     iso(x + w - 0.05, y + d + 0.01, z0 + 14),
                     iso(x + 0.05, y + d + 0.01, z0 + 14)],
                    "#F0B45A", opacity=0.16))
    for k in range(4):
        z = z0 + 24 + k * 24
        out.append(box(x + 0.02, y + 0.02, w - 0.04, d - 0.04, 4, "#6B4526", z0=z))
        for i in range(int((w - 0.4) / 0.32)):
            col = ["#48663C", "#7A2F22", "#8A6B3E", "#2F4E5E", "#6B3A55", "#B08A4A"][(k * 2 + i) % 6]
            alto_b = 12 + (i * 7 + k * 11) % 9
            bx0 = x + 0.16 + i * 0.32
            out.append(box(bx0, y + 0.06, 0.11, 0.18, alto_b, col, z0=z + 4))
            out.append(box(bx0 + 0.04, y + 0.10, 0.04, 0.06, 5, col, z0=z + 4 + alto_b))
            out.append(box(bx0 + 0.02, y + 0.04, 0.08, 0.01, 4, "#E8DCC0", z0=z + 7))
    return "".join(out)


def blackboard_svg(x, y, w=3.0, z0=30):
    """Pizarra con los criterios y la nota: lo que corrige el profesor."""
    out = [box(x, y, w, 0.12, 116, "#4A3320", z0=z0)]
    out.append(poly([iso(x + 0.07, y + 0.13, z0 + 110), iso(x + w - 0.07, y + 0.13, z0 + 110),
                     iso(x + w - 0.07, y + 0.13, z0 + 8), iso(x + 0.07, y + 0.13, z0 + 8)],
                    "#1E2E1C"))
    out.append(box(x + 0.08, y + 0.05, w - 0.16, 0.10, 3, "#6B4526", z0=z0 + 6))
    for i in range(3):
        out.append(box(x + 0.3 + i * 0.22, y + 0.06, 0.09, 0.05, 2, "#E8DCC0", z0=z0 + 9))

    # texto: va en el plano de la pared (por eso el skew)
    tx, ty = iso(x + 0.10, y + 0.14, z0 + 92)
    criterios = [("VOZ DE MARCA", "8,5"), ("CLARIDAD", "9,0"), ("GANCHO", "8,0"),
                 ("PRECIO", "9,5"), ("CTA", "8,0")]
    alto_fila = 17
    filas = "".join(
        f'<g class="fila" style="--i:{i}">'
        f'<text x="0" y="{i * alto_fila}" font-family="Consolas,monospace" font-size="7.4" '
        f'letter-spacing=".4" fill="#CFE3C4" opacity=".95">{nom}</text>'
        f'<text x="112" y="{i * alto_fila}" text-anchor="end" font-family="Consolas,monospace" '
        f'font-size="7.4" fill="#E9B96E">{nota}</text>'
        f'<path d="M0,{i * alto_fila + 4.5} L112,{i * alto_fila + 4.5}" stroke="#CFE3C4" '
        f'stroke-width=".4" opacity=".22"/></g>'
        for i, (nom, nota) in enumerate(criterios))

    y_fin = len(criterios) * alto_fila
    return (out[0] + "".join(out[1:4]) +
            f'<g class="pizarra" transform="translate({tx:.0f},{ty:.0f}) skewY(26.565)">'
            f'<text x="0" y="-11" font-family="Georgia,serif" font-size="8" '
            f'letter-spacing="1.4" fill="#D9B25A">INFORME</text>'
            f'{filas}'
            f'<g class="notafinal">'
            f'<path d="M0,{y_fin + 3} L112,{y_fin + 3}" stroke="#CFE3C4" stroke-width=".8" '
            f'opacity=".5"/>'
            f'<text x="0" y="{y_fin + 18}" font-family="Georgia,serif" font-size="9" '
            f'letter-spacing=".6" fill="#FFD98A">NOTA FINAL</text>'
            f'<text x="96" y="{y_fin + 19}" text-anchor="end" font-family="Georgia,serif" '
            f'font-size="15" fill="#FFD98A">8,6</text>'
            f'<text x="112" y="{y_fin + 19}" text-anchor="end" font-family="Georgia,serif" '
            f'font-size="8" fill="#8FBF6E">/10</text></g></g>')


def lectern_svg(x, y):
    out = [box(x, y, 0.5, 0.42, 34, "#4A2C1A")]
    out.append(box(x - 0.05, y + 0.02, 0.6, 0.36, 5, "#6B3A22", z0=34))
    out.append(box(x + 0.02, y + 0.05, 0.44, 0.26, 2, "#EDE3CC", z0=39))
    return "".join(out)


# ─────────────────────── herramientas (con clases para animar) ────
def tool_typewriter(x, y, z0=40):
    """Máquina de escribir: rodillo, carro móvil, teclado y papel."""
    out = [box(x, y, 0.70, 0.52, 7, "#20201C", z0=z0)]
    out.append(box(x - 0.02, y - 0.02, 0.74, 0.56, 5, "#3E382F", z0=z0 + 7))
    out.append(box(x + 0.04, y + 0.04, 0.60, 0.30, 4, "#4A453E", z0=z0 + 12))
    for i in range(5):
        for k in range(3):
            out.append(box(x + 0.08 + i * 0.11, y + 0.08 + k * 0.08, 0.06, 0.05, 2.5,
                           "#E8DCC0", z0=z0 + 16))
    # carro (se mueve al escribir)
    cx, cy = iso(x + 0.20, y - 0.06, z0 + 22)
    out.append(f'<g class="carro">'
               f'<rect x="{cx:.0f}" y="{cy - 6:.0f}" width="40" height="7" rx="2" fill="#2A2620"/>'
               f'<rect x="{cx + 2:.0f}" y="{cy - 12:.0f}" width="36" height="7" rx="3" fill="#6B6355"/>'
               f'<rect x="{cx + 6:.0f}" y="{cy - 34:.0f}" width="28" height="24" fill="#F4EDDB"/>'
               f'<rect x="{cx + 6:.0f}" y="{cy - 30:.0f}" width="28" height="1.2" fill="#B9AF9A"/>'
               f'<rect x="{cx + 6:.0f}" y="{cy - 25:.0f}" width="28" height="1.2" fill="#B9AF9A"/>'
               f'<rect x="{cx + 6:.0f}" y="{cy - 20:.0f}" width="18" height="1.2" fill="#B9AF9A"/>'
               f'</g>')
    # lámpara de escritorio
    lx, ly = iso(x - 0.16, y + 0.42, z0 + 6)
    out.append(f'<rect x="{lx - 2:.0f}" y="{ly - 22:.0f}" width="3" height="22" fill="#8A6B3E"/>')
    out.append(f'<path d="M{lx - 10:.0f},{ly - 24:.0f} Q{lx:.0f},{ly - 36:.0f} {lx + 10:.0f},{ly - 24:.0f} Z" '
               f'fill="#3E6B52"/>')
    out.append(f'<circle cx="{lx:.0f}" cy="{ly - 20:.0f}" r="4" fill="#FFE9AE"/>')
    return "".join(out)


def tool_camera(x, y):
    """Cámara de fuelle sobre trípode, con flash que dispara."""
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
    out.append(f'<circle cx="{cx + 26:.0f}" cy="{cy - 65:.0f}" r="3.5" fill="#7FA8B8"/>')
    # foco del flash: el fogonazo sale DELANTE del objetivo, no tapado por el cuerpo
    out.append(f'<rect x="{cx - 30:.0f}" y="{cy - 94:.0f}" width="20" height="14" rx="2" '
               f'fill="#D9D2C0"/>')
    out.append(f'<circle cx="{cx - 20:.0f}" cy="{cy - 87:.0f}" r="4.5" fill="#FFF6DC"/>')
    out.append(f'<g class="flash">'
               f'<circle cx="{cx + 30:.0f}" cy="{cy - 64:.0f}" r="48" fill="url(#flashGrad)"/>'
               f'<circle cx="{cx + 30:.0f}" cy="{cy - 64:.0f}" r="14" fill="#FFFDF4"/>'
               f'</g>')
    return "".join(out)


def tool_reels(x, y, z0=40):
    out = []
    for (dx, dy) in ((0.0, 0.0), (0.34, 0.06)):
        cx, cy = iso(x + dx, y + dy, z0 + 14)
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="12" fill="#2A2622"/>')
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="8" fill="#4A443C"/>')
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="2.6" fill="#C6A05B"/>')
    # fotos que se van apilando
    for i in range(3):
        px, py = iso(x + 0.18 + i * 0.06, y + 0.34, z0 + 2 + i * 2)
        out.append(f'<g class="carta" style="--i:{i}">'
                   f'<rect x="{px:.0f}" y="{py - 14:.0f}" width="18" height="14" rx="1" '
                   f'fill="#F2EADA" stroke="#9A917E" stroke-width=".7"/></g>')
    return "".join(out)


def tool_newspaper(x, y, z0=26):
    """Carta y lupa sobre la mesa del investigador."""
    out = [box(x, y, 0.58, 0.40, 2, "#F2EADA", z0=z0)]
    for k in range(4):
        out.append(box(x + 0.05, y + 0.06 + k * 0.08, 0.46, 0.025, 1, "#8E8571", z0=z0 + 2))
    out.append(box(x + 0.06, y + 0.05, 0.20, 0.03, 1.5, "#8E2B2B", z0=z0 + 2))
    cx, cy = iso(x + 0.62, y + 0.30, z0 + 12)
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="#BFE0E8" opacity=".28"/>')
    out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="9" fill="none" stroke="#C6A05B" '
               f'stroke-width="2.5"/>')
    out.append(f'<path d="M{cx + 6:.0f},{cy + 6:.0f} L{cx + 15:.0f},{cy + 15:.0f}" '
               f'stroke="#8A5A2A" stroke-width="3.5"/>')
    return "".join(out)


def tool_shaker(x, y, z0=60):
    out = [box(x, y, 0.20, 0.20, 20, "#B9BCC0", z0=z0),
           box(x + 0.05, y + 0.05, 0.10, 0.10, 6, "#9BA0A6", z0=z0 + 20),
           box(x + 0.07, y + 0.07, 0.06, 0.06, 4, "#C6A05B", z0=z0 + 26)]
    return "".join(out)


def tool_cocktail(x, y, z0=26):
    """Copa servida sobre la mesa (la que deja el bartender)."""
    cx, cy = iso(x, y, z0)
    return (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="11" ry="5.5" fill="#E8DCC0" opacity=".85"/>'
            f'<g class="copa"><path d="M{cx - 7:.0f},{cy - 8:.0f} L{cx + 7:.0f},{cy - 8:.0f} '
            f'L{cx + 3.5:.0f},{cy - 24:.0f} L{cx - 3.5:.0f},{cy - 24:.0f} Z" '
            f'fill="#C46A2E" opacity=".85"/>'
            f'<path d="M{cx - 7:.0f},{cy - 8:.0f} L{cx + 7:.0f},{cy - 8:.0f} '
            f'L{cx + 5:.0f},{cy - 12:.0f} L{cx - 5:.0f},{cy - 12:.0f} Z" fill="#E8DCC0" '
            f'opacity=".5"/>'
            f'<rect x="{cx - 1:.0f}" y="{cy - 32:.0f}" width="2" height="10" fill="#E8DCC0" '
            f'opacity=".6"/></g>')


def tool_clapper(x, y, z0=0.0):
    """Claqueta de cine sobre trípode, para el agente de vídeo."""
    out = [box(x, y, 0.58, 0.44, 4, "#1E1A16", z0=z0 + 26)]
    out.append(box(x, y - 0.02, 0.58, 0.10, 3, "#C6A05B", z0=z0 + 30))
    for i in range(5):
        out.append(box(x + 0.06 + i * 0.11, y - 0.02, 0.06, 0.10, 3, "#EFE6D2", z0=z0 + 30))
    for dx in (-0.20, 0.0, 0.20):
        out.append(box(x + 0.28 + dx, y + 0.14, 0.04, 0.04, 26, "#2E2A26", z0=z0))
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
    c = dict(o=PAL["o"], k=PAL["k"], w=shirt, s=skin, S=PAL["S"], g=accent,
             h=coat, H=coat_dark or shade(coat, 0.62), p=trousers, a=accent)
    capas = []

    def R(x0, y0, x1, y1, col):
        capas.append((x0, y0, x1, y1, c.get(col, col)))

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

    if sleeves:
        R(2.6, 12, 4, 17, "h"); R(10, 12, 11.4, 17, "h")
        R(2.8, 17, 3.8, 19.4, "s"); R(10.2, 17, 11.2, 19.4, "s")
    else:
        R(2.6, 12, 4, 19, "h"); R(10, 12, 11.4, 19, "h")
        R(2.8, 19, 3.8, 20.4, "s"); R(10.2, 19, 11.2, 20.4, "s")

    cuerpo = _rects(capas, scale)
    # las piernas van aparte para poder animar el paso
    izq = _rects([(4.4, largo, 6.4, 24, c["p"]), (4.2, 24, 6.6, 25.6, c["k"])], scale)
    der = _rects([(7.6, largo, 9.6, 24, c["p"]), (7.4, 24, 9.8, 25.6, c["k"])], scale)

    w, h = 14 * scale, 26 * scale
    tx = f"translate({-w / 2:.0f},{-h:.0f})"
    if flip:
        tx = f"translate({w / 2:.0f},{-h:.0f}) scale(-1,1)"
    return (f'<g transform="{tx}"><g class="figura">{cuerpo}'
            f'<g class="piernas"><g class="pierna izq">{izq}</g>'
            f'<g class="pierna der">{der}</g></g></g></g>')


# ─────────────────────────── agentes ─────────────────────────────
AGENTS = [
    dict(id="investigador", nombre="EL INVESTIGADOR", x=3.00, y=4.35, flip=False,
         etiqueta=132,
         papel="Lee la carta y busca la historia de cada cóctel.",
         p=dict(hat="trench", coat="#7A6440", coat_dark="#4E3E24", trousers="#2E2A22",
                accent="#8E2B2B", long_coat=True)),
    dict(id="bartender", nombre="EL BARTENDER", x=6.05, y=1.35, flip=False,
         etiqueta=150,
         papel="Prepara el cóctel y lo deja en la mesa del ilustrador.",
         p=dict(hat="hair", coat="#7A2B2B", coat_dark="#4A1414", trousers="#1A1510",
                accent="#C6A05B", apron="#EDE3CC", bowtie=True, sleeves=True)),
    dict(id="redactor", nombre="EL REDACTOR", x=9.55, y=0.95, flip=False,
         etiqueta=150,
         papel="Escribe los textos de cada slide y el pie bilingüe.",
         p=dict(hat="fedora", coat="#39414A", coat_dark="#232A32", trousers="#231E18",
                accent="#8E2B2B")),
    dict(id="ilustrador", nombre="EL ILUSTRADOR", x=4.30, y=7.10, flip=False,
         etiqueta=118,
         papel="Fotografía el cóctel con la luz de tungsteno del local.",
         p=dict(hat="beret", coat="#6B5A32", coat_dark="#3E3418", trousers="#2A2418",
                accent="#8E2B2B")),
    dict(id="montador", nombre="EL MONTADOR", x=11.45, y=0.95, flip=False,
         etiqueta=150,
         papel="Monta los slides, la tipografía y el ZIP.",
         p=dict(hat="cap", coat="#41304A", coat_dark="#281D30", trousers="#241C1A",
                accent="#C6A05B", apron="#3A352E")),
    dict(id="profesor", nombre="EL PROFESOR", x=14.30, y=2.30, flip=True,
         etiqueta=214,
         papel="Corrige el carrusel y escribe las notas en la pizarra.",
         p=dict(hat="cap", coat="#4A4438", coat_dark="#2C2820", trousers="#2A2620",
                accent="#8E2B2B", bowtie=True, beard=True, glasses=True)),
]

# herramienta propia de cada agente (va aparte para poder animarla)
PROPS = {
    "investigador": lambda x, y: tool_newspaper(x + 0.42, y + 0.55, z0=26),
    "bartender": lambda x, y: tool_shaker(x + 0.60, y + 0.55),
    "redactor": lambda x, y: tool_typewriter(x - 0.32, y + 0.42),
    "ilustrador": lambda x, y: tool_camera(x + 0.95, y + 0.05),
    "montador": lambda x, y: tool_reels(x - 0.38, y + 0.38),
    "profesor": lambda x, y: "",
}


def agents_svg():
    """Devuelve piezas sueltas con su profundidad, para que el orden sea correcto."""
    piezas, anclas = [], []
    for a in AGENTS:
        sx, sy = iso(a["x"], a["y"], 0)
        interior = (
            '<g class="mover">'
            '<ellipse class="sombra" cx="0" cy="0" rx="19" ry="9" fill="#000" opacity=".42"/>'
            f'<g class="cuerpo">{persona(4.7, a["flip"], **a["p"])}</g>'
            '<g class="aura"><ellipse cx="0" cy="-40" rx="36" ry="52" fill="#F0B45A" '
            'opacity="0"/></g></g>')

        piezas.append((depth(a["x"], a["y"]),
                       f'<g class="agente" data-id="{a["id"]}" '
                       f'transform="translate({sx:.0f},{sy:.0f})">{interior}</g>'))

        # el camarero necesita un doble que ande por delante del mostrador
        if a["id"] == "bartender":
            # rodea la barra por el extremo derecho en vez de atravesarla
            p1 = (8.75, 1.35)      # sale por el lado de la barra
            p2 = (8.75, 7.55)      # baja por el pasillo
            p3 = (5.95, 7.55)      # llega a la mesa del ilustrador
            def desp(p):
                return iso(p[0], p[1])[0] - sx, iso(p[0], p[1])[1] - sy
            ax, ay = desp(p1)
            bx, by = desp(p2)
            cx2, cy2 = desp(p3)
            piezas.append((999,
                           f'<g class="agente espejo" data-id="bartender" '
                           f'style="--ax:{ax:.0f}px;--ay:{ay:.0f}px;'
                           f'--bx:{bx:.0f}px;--by:{by:.0f}px;'
                           f'--cx:{cx2:.0f}px;--cy:{cy2:.0f}px" '
                           f'transform="translate({sx:.0f},{sy:.0f})">'
                           f'<g class="mover">{interior.split(">", 1)[1]}</g></g>'))

        piezas.append((depth(a["x"], a["y"]) + 0.01,
                       f'<g class="prop" data-id="{a["id"]}">{PROPS[a["id"]](a["x"], a["y"])}</g>'))
        anclas.append(dict(id=a["id"], sx=sx, sy=sy, etiqueta=a["etiqueta"],
                           nombre=a["nombre"], papel=a["papel"]))
    return piezas, anclas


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


def bar_svg():
    """Devuelve (mueble de atrás, mostrador) por separado: van a distinta profundidad."""
    bx, by, bw, bd = 1.4, 1.50, 6.4, 1.05

    atras = [box(1.9, 0.10, 3.7, 0.34, 84, "#4A2E1E"),
             shelf_bar_svg(1.9, 0.10, 3.7, d=0.34, alto=104, z0=84),
             box(5.6, 0.10, 2.2, 0.34, 84, "#3E2416"),
             box(5.6, 0.10, 2.2, 0.34, 30, "#3A2416", z0=84)]

    out = []
    out.append(box(bx, by, bw, bd, 32, "#6B3A22"))
    for i in range(int(bw / 0.34)):
        out.append(box(bx + 0.08 + i * 0.34, by + bd - 0.02, 0.20, 0.04, 24, "#5A2E1A", z0=4))
    out.append(box(bx - 0.06, by - 0.06, bw + 0.12, bd + 0.12, 8, "#7A4629", z0=32,
                   top="#A8643A", right="#57301C"))
    out.append(poly([iso(bx - 0.06, by + bd + 0.06, 40), iso(bx + bw + 0.06, by + bd + 0.06, 40),
                     iso(bx + bw + 0.06, by + bd + 0.06, 37), iso(bx - 0.06, by + bd + 0.06, 37)],
                    "#C6A05B"))
    r0, r1 = iso(bx + 0.2, by + bd + 0.32, 10), iso(bx + bw - 0.2, by + bd + 0.32, 10)
    out.append(f'<path d="M{r0[0]:.0f},{r0[1]:.0f} L{r1[0]:.0f},{r1[1]:.0f}" stroke="#D8B26A" '
               f'stroke-width="6" stroke-linecap="round"/>')
    for t in (0.03, 0.5, 0.97):
        px, py = iso(bx + 0.2 + (bw - 0.4) * t, by + bd + 0.32, 0)
        out.append(f'<path d="M{px:.0f},{py:.0f} L{px:.0f},{py - 12:.0f}" stroke="#8A6B3E" '
                   f'stroke-width="4"/>')
    for i in range(3):
        cxp, cyp = iso(bx + 0.8 + i * 1.5, by + 0.70, 60)
        out.append(f'<ellipse cx="{cxp:.0f}" cy="{cyp:.0f}" rx="9" ry="4.5" fill="#E8DCC0" '
                   f'opacity=".8"/>')
        out.append(f'<path d="M{cxp - 5:.0f},{cyp - 6:.0f} L{cxp + 5:.0f},{cyp - 6:.0f} '
                   f'L{cxp + 3:.0f},{cyp - 20:.0f} L{cxp - 3:.0f},{cyp - 20:.0f} Z" '
                   f'fill="#DFE8EA" opacity=".45"/>')
    return "".join(atras), "".join(out)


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
    a, b = iso(4.9, 5.6), iso(9.2, 5.6)
    c, d = iso(9.2, 9.2), iso(4.9, 9.2)
    return (poly([a, b, c, d], "#3A1418", opacity=0.85)
            + poly([iso(5.2, 5.9), iso(8.9, 5.9), iso(8.9, 8.9), iso(5.2, 8.9)],
                   "#4A1A1E", opacity=0.8)
            + poly([iso(5.6, 6.3), iso(8.5, 6.3), iso(8.5, 8.5), iso(5.6, 8.5)],
                   "#571F24", opacity=0.5))


def sala_edicion_svg() -> str:
    """Sala de edición al fondo: suelo, mampara lateral y rótulo (sin pared delante)."""
    x0, x1, y1 = 8.6, 12.5, 3.4
    alto = 150
    out = []
    a, b = iso(x0, 0), iso(x1, 0)
    c, d = iso(x1, y1), iso(x0, y1)
    out.append(poly([a, b, c, d], "#3A2A1C"))
    for i in range(8):
        t = (i + 1) / 9
        p1 = iso(x0, (y1) * t)
        p2 = iso(x1, (y1) * t)
        out.append(f'<path d="M{p1[0]:.0f},{p1[1]:.0f} L{p2[0]:.0f},{p2[1]:.0f}" '
                   f'stroke="#2A1E14" stroke-width="1.3" opacity=".8"/>')
    # mampara izquierda con hueco de paso (la derecha es el despacho)
    for (ya, yb) in ((0.0, 1.1), (2.3, y1)):
        out.append(box(x0, ya, 0.20, yb - ya, alto, "#4A2A20"))
        out.append(poly([iso(x0, ya, alto), iso(x0 + 0.20, ya, alto),
                         iso(x0 + 0.20, ya, alto - 6), iso(x0, ya, alto - 6)], "#8A6B3E"))
    out.append(box(x0, 1.1, 0.20, 1.2, 44, "#4A2A20", z0=alto - 44))
    # rótulo sobre la puerta
    tx, ty = iso(x0 + 0.02, 0.55, alto - 22)
    out.append(f'<g transform="translate({tx:.0f},{ty:.0f}) skewY(-26.565)">'
               f'<rect x="-50" y="-11" width="100" height="16" fill="#1B120C" '
               f'stroke="#8A6B3E" stroke-width="1"/>'
               f'<text x="0" y="2" text-anchor="middle" font-family="Georgia,serif" font-size="8" '
               f'letter-spacing="1.2" fill="#D9B25A">SALA DE EDICIÓN</text></g>')
    return "".join(out)


def piano_svg(x, y) -> str:
    """Piano vertical arrimado a la pared: cuerpo, teclado y banqueta."""
    out = [box(x, y, 1.7, 0.55, 62, "#2E2620")]
    out.append(box(x + 0.04, y + 0.04, 1.6, 0.47, 5, "#3A2A20", z0=62))
    out.append(box(x + 0.10, y + 0.30, 1.5, 0.22, 2, "#EFE6D2", z0=52))
    out.append(box(x + 0.10, y + 0.30, 1.5, 0.22, 7, "#EFE6D2", z0=40))
    for i in range(11):
        out.append(box(x + 0.16 + i * 0.13, y + 0.32, 0.05, 0.10, 3, "#1A1510", z0=47))
    out.append(box(x + 0.20, y + 0.72, 0.9, 0.30, 20, "#3A1518"))
    out.append(box(x + 0.20, y + 0.72, 0.9, 0.30, 4, "#5C1F24", z0=20))
    return "".join(out)


def scene_svg():
    objs = [(0, floor_svg()), (0, rug_svg()), (0.1, despacho_svg()),
            (0.12, sala_edicion_svg())]
    piezas, anclas = agents_svg()

    atras_bar, mostrador = bar_svg()
    objs.append((0.15, atras_bar))         # estantería: al fondo del todo
    objs.append((2.56, mostrador))         # mostrador: tapa al camarero hasta el pecho
    objs.append((depth(2.0, 2.9), stool_svg(2.0, 2.95) + stool_svg(3.2, 2.95)
                 + stool_svg(4.4, 2.95)))
    # mesa del investigador, delante de él
    objs.append((depth(3.3, 5.0), table_svg(3.40, 5.05, 0.60, tablero="#E8DCC0")
                 + chair_svg(2.95, 3.70)))
    # mesa del ilustrador con la copa que deja el bartender
    objs.append((depth(5.1, 7.5), table_svg(5.15, 7.55, 0.52, tablero="#E8DCC0")
                 + tool_cocktail(5.15, 7.55, z0=26)))
    # rincón de tertulia del bar
    objs.append((depth(7.3, 6.6), table_svg(7.55, 6.75, 0.56, tablero="#E8DCC0")
                 + chair_svg(6.95, 7.45) + chair_svg(8.25, 7.45)))
    objs.append((depth(7.9, 3.9), piano_svg(8.05, 3.95)))
    objs.append((depth(2.2, 8.9), box(2.2, 8.9, 0.8, 0.8, 52, "#5A3B22")
                 + box(2.18, 8.88, 0.84, 0.84, 4, "#3A3A38", z0=14)
                 + box(2.18, 8.88, 0.84, 0.84, 4, "#3A3A38", z0=40)))
    objs.append((depth(2.0, 2.2), tool_gramophone(2.05, 2.20)))
    # sala de edición: dos mesas de trabajo mirando al frente
    objs.append((depth(9.0, 1.55), desk_svg(9.0, 1.55, 1.55, 0.9) + chair_svg(9.55, 2.55)))
    objs.append((depth(10.9, 1.55), desk_svg(10.9, 1.55, 1.55, 0.9) + chair_svg(11.45, 2.55)))
    objs.append((depth(12.05, 2.75), box(12.05, 2.75, 0.6, 0.55, 78, "#3E3A36")
                 + box(12.10, 2.80, 0.5, 0.05, 16, "#4E4A44", z0=16)
                 + box(12.10, 2.80, 0.5, 0.05, 16, "#4E4A44", z0=40)))
    # despacho del profesor: pizarra con criterios y atril
    objs.append((depth(12.9, 0.2), blackboard_svg(12.45, 0.12, 3.3, z0=24)))
    objs.append((depth(13.3, 3.0), lectern_svg(13.4, 3.05)))
    objs.append((0.05, frame_svg()))
    objs.extend(piezas)

    objs.sort(key=lambda t: t[0])
    cuerpo = "".join(s for _, s in objs)
    luces = (lamp_svg(3.0, 2.4) + lamp_svg(6.2, 3.8) + lamp_svg(7.6, 6.8)
             + lamp_svg(11.6, 4.6) + lamp_svg(14.4, 4.6) + lamp_svg(4.9, 8.4)
             + lamp_svg(14.2, 1.0))
    return cuerpo, anclas, luces


# ─────────────────────────── página ─────────────────────────────
def build() -> None:
    cuerpo, anchors, luces = scene_svg()

    etiquetas = "".join(
        f'<div class="et" data-id="{a["id"]}" '
        f'data-x="{(a["sx"] - X0) / VIEW_W * 100:.2f}" '
        f'data-y="{(a["sy"] - Y0 - a["etiqueta"]) / VIEW_H * 100:.2f}" '
        f'style="left:{(a["sx"] - X0) / VIEW_W * 100:.2f}%; '
        f'top:{(a["sy"] - Y0 - a["etiqueta"]) / VIEW_H * 100:.2f}%">'
        f'<span class="nom">{a["nombre"]}</span>'
        f'<span class="estado">esperando</span></div>'
        for a in anchors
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

  /* quieto: respira sin despegar los pies del suelo */
  .agente .figura{{animation:resp 3.6s ease-in-out infinite;transform-origin:bottom center}}
  @keyframes resp{{0%,100%{{transform:scaleY(1)}}50%{{transform:scaleY(1.012)}}}}
  .agente.activa .figura{{animation:trabaja .5s ease-in-out infinite}}
  @keyframes trabaja{{0%,100%{{transform:scaleY(1)}}50%{{transform:scaleY(.985)}}}}
  .agente.activa .aura ellipse{{opacity:.16;animation:aura 1.6s ease-in-out infinite}}
  @keyframes aura{{0%,100%{{opacity:.10}}50%{{opacity:.26}}}}
  .agente{{transition:filter .3s}}
  .agente.activa{{filter:drop-shadow(0 0 10px #F0B45A)}}

  /* andar: las piernas dan el paso y el cuerpo cabecea */
  .agente.andando .pierna.izq{{animation:paso .46s linear infinite;transform-origin:top center}}
  .agente.andando .pierna.der{{animation:paso .46s linear infinite reverse;
    transform-origin:top center}}
  @keyframes paso{{0%{{transform:translate(0,0)}}25%{{transform:translate(-1.6px,-1.6px)}}
    50%{{transform:translate(0,0)}}75%{{transform:translate(1.6px,-1.6px)}}100%{{transform:translate(0,0)}}}}
  .agente.andando .figura{{animation:cabecea .46s ease-in-out infinite}}
  @keyframes cabecea{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-1.2px)}}}}

  /* el camarero que sale de la barra: es la misma figura, dibujada encima de todo */
  .espejo{{display:none}}
  .espejo.sale{{display:block}}
  .agente.oculto{{opacity:0}}
  .agente.camina .mover{{animation:camina var(--dur,7s) ease-in-out both}}
  @keyframes camina{{
    0%{{transform:translate(0,0)}}
    16%{{transform:translate(var(--ax),var(--ay))}}
    40%{{transform:translate(var(--bx),var(--by))}}
    72%,100%{{transform:translate(var(--cx),var(--cy))}}}}

  /* flash de la cámara */
  .prop[data-id="ilustrador"] .flash circle{{opacity:0}}
  .prop.activa[data-id="ilustrador"] .flash circle{{animation:flasheo 1.6s infinite}}
  @keyframes flasheo{{0%,62%,100%{{opacity:0}} 66%{{opacity:1}} 72%{{opacity:.55}}
    80%{{opacity:0}}}}

  /* carro de la máquina de escribir */
  .prop.activa[data-id="redactor"] .carro{{animation:carro .42s steps(3,end) infinite}}
  @keyframes carro{{0%{{transform:translateX(0)}}50%{{transform:translateX(-7px)}}100%{{transform:translateX(0)}}}}

  /* fotos apilándose */
  .prop.activa[data-id="montador"] .carta{{animation:apila 1.5s ease-in-out infinite;
    animation-delay:calc(var(--i) * .18s); transform-origin:bottom center}}
  @keyframes apila{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-3px)}}}}

  /* pizarra del profesor */
  .pizarra .fila, .pizarra .notafinal{{opacity:.55; transition:opacity .4s}}
  .pizarra.activa .fila{{opacity:1; transition-delay:calc(var(--i) * .7s)}}
  .pizarra.activa .notafinal{{opacity:1; transition-delay:4.2s}}

  /* depuración: congela las animaciones a mitad para poder revisarlas (solo con ?t=1) */
  body.dbg .espejo{{display:block}}
  body.dbg .agente[data-id="bartender"]:not(.espejo){{opacity:0}}
  body.dbg .espejo .mover{{animation:camina 7s both;
    animation-play-state:paused; animation-delay:-3.5s}}
  body.dbg .espejo .pierna.izq{{animation:paso .46s linear infinite;
    animation-play-state:paused; animation-delay:-.115s}}
  body.dbg .prop[data-id="ilustrador"] .flash circle{{animation:flasheo 1.6s infinite;
    animation-play-state:paused; animation-delay:-1.08s}}
  body.dbg .prop[data-id="redactor"] .carro{{animation:carro .42s infinite;
    animation-play-state:paused; animation-delay:-.21s}}
  body.dbg .pizarra .fila, body.dbg .pizarra .notafinal{{opacity:1}}

  #burbuja{{position:absolute;left:50%;bottom:96px;transform:translate(-50%,10px);
    max-width:min(720px,84%);padding:10px 18px;background:rgba(10,18,12,.93);
    border:2px solid #6E8A5A;border-radius:10px;font-family:Consolas,monospace;font-size:12px;
    line-height:1.5;color:#DFF0D2;opacity:0;transition:opacity .25s,transform .25s;
    pointer-events:none;z-index:9;box-shadow:0 10px 26px rgba(0,0,0,.65);text-align:center}}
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
      <radialGradient id="flashGrad">
        <stop offset="0%" stop-color="#FFFDF2" stop-opacity=".95"/>
        <stop offset="55%" stop-color="#FFE9AE" stop-opacity=".35"/>
        <stop offset="100%" stop-color="#FFE9AE" stop-opacity="0"/>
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
  investigador: {{nombre:'EL INVESTIGADOR', papel:'Lee la carta y busca la historia de cada cóctel.'}},
  bartender:    {{nombre:'EL BARTENDER',    papel:'Prepara el cóctel y lo deja en la mesa del ilustrador.'}},
  redactor:     {{nombre:'EL REDACTOR',     papel:'Escribe los textos de cada slide y el pie bilingüe.'}},
  ilustrador:   {{nombre:'EL ILUSTRADOR',   papel:'Fotografía el cóctel con la luz de tungsteno del local.'}},
  montador:     {{nombre:'EL MONTADOR',     papel:'Monta los slides, la tipografía, el ZIP y el pie de foto.'}},
  profesor:     {{nombre:'EL PROFESOR',     papel:'Revisa el carrusel en su despacho y escribe las notas.'}}
}};
const ETAPA = {{research:'investigador', writing:'redactor', bartender:'bartender',
  images:'ilustrador', layout:'montador', export:'montador',
  review:'profesor', done:null}};

// el guion de la escena: cada agente tiene su tiempo para hablar
let temaActual = null, slidesJob = null;
const CARTAS = {{}};
fetch('/api/carta').then(r => r.json()).then(lista => {{
  (lista || []).forEach(it => {{ if (it && it.nombre) CARTAS[it.nombre] = it; }});
}}).catch(() => {{}});

function guion() {{
  const t = temaActual || 'la carta';
  const it = CARTAS[t] || {{}};
  const ing = (it.ingredientes || []).slice(0, 3).join(', ');
  const precio = it.precio ? ', ' + String(it.precio).replace('.', ',') + ' €' : '';
  const fotos = slidesJob || 'unas';
  return [
    ['investigador', 'Leyendo la carta… «' + t + precio + '». Aquí hay historia.', 'leyendo la carta'],
    ['bartender',    (ing ? ing + '. ' : '') + 'Lo preparo y lo dejo en tu mesa.', 'preparando el cóctel'],
    ['bartender',    'Aquí tienes el «' + t + '», listo para la foto.', 'sirviendo en la mesa'],
    ['ilustrador',   'Flash. ' + fotos + ' fotos del «' + t + '»: barra, manos y mesa.', 'fotografiando'],
    ['redactor',     'Titular, dos frases y el pie en español y en inglés.', 'escribiendo el post'],
    ['montador',     'Texto encima, numeración, ZIP y pie de foto.', 'montando el carrusel'],
  ];
}}
const MS_TURNO_MIN = 7000;   // mínimo por agente
let MS_TURNO = 7000;         // se ajusta según cuántas fotos se han pedido
let estadoJob = 'idle', esperando = false;

const $ = id => document.getElementById(id);
let activo = null, encargos = 0, ultimoEvento = -1;
let enGuion = false, iGuion = 0, tGuion = null, ultimoJob = null;

function ficha(id, texto, estado) {{
  const a = AG[id];
  $('p-nombre').textContent = a ? a.nombre : 'LA SALA';
  $('p-texto').textContent = texto || (a ? a.papel : '');
  if (estado) $('t-estado').textContent = estado;
}}

function activar(id, mensaje, estado, paso) {{
  const andando = id === 'bartender' && (paso || '').includes('sirviendo');

  document.querySelectorAll('.agente').forEach(g => {{
    const espejo = g.classList.contains('espejo');
    g.classList.toggle('activa', g.dataset.id === id);
    g.classList.toggle('andando', espejo && andando);
    g.classList.toggle('camina', espejo && andando);
    g.classList.toggle('sale', espejo && andando);
    if (espejo && andando) g.style.setProperty('--dur', (MS_TURNO / 1000) + 's');
    // el de la barra se esconde mientras el doble cruza la sala
    g.classList.toggle('oculto', !espejo && g.dataset.id === 'bartender' && andando);
  }});
  document.querySelectorAll('.prop').forEach(g => g.classList.toggle('activa', g.dataset.id === id));
  document.querySelectorAll('.pizarra').forEach(g => g.classList.toggle('activa', id === 'profesor'));

  // mientras el camarero cruza la sala, su cartel se esconde (está en otro sitio)
  const etBart = document.querySelector('.et[data-id="bartender"]');
  if (etBart) etBart.style.opacity = andando ? '0' : '';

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
    $('b-cab').textContent = a.nombre;
    $('b-txt').textContent = mensaje || a.papel;
    b.classList.add('on');
  }} else {{
    b.classList.remove('on');
  }}
  ficha(id, mensaje, estado);
}}

/* ── el guion: cada agente tiene su turno, y el profesor espera si hace falta ── */
function arrancarGuion(slides) {{
  clearTimeout(tGuion);
  const estimado = (Number(slides) || 4) * 9500 + 18000;   // lo que suele tardar de verdad
  MS_TURNO = Math.min(16000, Math.max(MS_TURNO_MIN, Math.round(estimado / guion().length)));
  enGuion = true;
  iGuion = 0;
  esperando = false;
  $('h-estado').textContent = 'trabajando';
  (function paso() {{
    const G = guion();
    if (iGuion >= G.length) {{ turnoProfesor(); return; }}
    const [id, txt, est] = G[iGuion++];
    activar(id, txt, est, est);
    // el guion se ajusta al carrusel en los dos sentidos
    const restantes = G.length - iGuion;
    let ms = MS_TURNO;
    if (estadoJob === 'ok') {{
      ms = Math.min(ms, 2400);                       // ya está listo: que no se eternice
    }} else if (estadoJob === 'running' && restantes <= 2) {{
      ms = Math.round(MS_TURNO * 1.8);               // aún cuece: alargar los últimos
    }}
    tGuion = setTimeout(paso, ms);
  }})();
}}

let esperaProfesor = 0;

/* el profesor se pone a evaluar y no suelta el turno hasta que hay carrusel */
function turnoProfesor() {{
  esperaProfesor = 0;
  activar('profesor', 'Evaluando el carrusel: voz de marca, claridad, gancho, precio y llamada a la acción…', 'evaluando');
  $('h-estado').textContent = 'evaluando';
  tGuion = setTimeout(comprobarEvaluacion, estadoJob === 'ok' ? 400 : 1800);
}}

function comprobarEvaluacion() {{
  esperaProfesor += 1.8;
  // con carrusel listo, o si es una simulación sin encargo real, se pone la nota
  const listo = estadoJob === 'ok';
  const simulacion = estadoJob !== 'running' && esperaProfesor >= 7;
  if (listo || simulacion) {{
    mostrarNota();
    return;
  }}
  tGuion = setTimeout(comprobarEvaluacion, 1800);
}}

function mostrarNota() {{
  enGuion = false;
  esperando = false;
  activar('profesor', 'Nota final: 8,6 sobre 10. Voz de marca 8,5 · Claridad 9 · Gancho 8 · Precio 9,5 · CTA 8.', 'poniendo la nota');
  $('h-estado').textContent = 'encargo entregado';
  $('t-estado').textContent = 'COMPLETADO';
  encargos++;
  $('t-encargos').textContent = encargos;
  setTimeout(() => activar(null), 6000);
}}

/* ── escucha al panel: arranca el guion cuando hay encargo nuevo ── */
async function sondeo() {{
  try {{
    const r = await fetch('/api/ultimo', {{cache:'no-store'}});
    const d = await r.json();
    estadoJob = d.status || 'idle';
    if (d.job && d.tema) {{ $('h-tema').textContent = d.tema; temaActual = d.tema; }}
    if (d.job && d.slides) slidesJob = d.slides;

    if (d.job && d.job !== ultimoJob && d.status === 'running') {{
      ultimoJob = d.job;
      arrancarGuion(d.slides);
    }}

    // si el trabajo termina antes que el guion, el guion sigue (es el espectáculo)
    if (d.job && d.job === ultimoJob && d.status === 'ok' && !enGuion && ultimoEvento < 0) {{
      $('h-estado').textContent = 'último encargo entregado';
      $('t-estado').textContent = 'COMPLETADO';
    }}
    ultimoEvento = -1;
  }} catch (e) {{}}
}}

document.querySelector('[data-sim]').onclick = arrancarGuion;
document.querySelector('[data-todo]').onclick = () => {{
  clearTimeout(tGuion);
  document.querySelectorAll('.agente').forEach(g => g.classList.add('activa'));
  document.querySelectorAll('.et').forEach(e => e.classList.add('activa'));
  document.querySelectorAll('.prop').forEach(g => g.classList.add('activa'));
  activar('investigador', 'Todos a la vez: el encargo completo en un turno.', 'en marcha');
  document.querySelectorAll('.agente').forEach(g => g.classList.add('activa'));
  $('t-activos').textContent = 6;
  setTimeout(() => {{
    document.querySelectorAll('.agente').forEach(g => g.classList.remove('activa'));
    document.querySelectorAll('.prop').forEach(g => g.classList.remove('activa'));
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
  if (e.key.toLowerCase() === 's') arrancarGuion();
  if (e.key === 'Escape') location.href = '/';
}});

sondeo();
setInterval(sondeo, 1200);
// solo para probar el ritmo: ?rapido finge que el carrusel ya está listo a los 12 s
if (location.search.includes('rapido')) {{ setTimeout(function(){{ estadoJob = 'ok'; }}, 12000); }}
if (location.search.includes('sim')) setTimeout(arrancarGuion, 600);
if (location.search.includes('camina')) document.querySelector('.agente[data-id="bartender"]').classList.add('camina');

if (location.search.includes('t=1')) {{
  document.body.classList.add('dbg');
  const _act = activar;
  activar = function (...a) {{
    console.log('PRUEBA-TURNO t=' + Math.round(performance.now()) + ' id=' + a[0] + ' estado=' + a[2]);
    return _act.apply(null, a);
  }};
  setTimeout(() => {{
    const esp = document.querySelector('.espejo');
    const fl = getComputedStyle(document.querySelector('.prop[data-id="ilustrador"] .flash circle')).opacity;
    const pz = getComputedStyle(document.querySelector('.pizarra .fila text'));
    const cr = getComputedStyle(document.querySelector('.prop[data-id="redactor"] .carro')).transform;
    console.log('PRUEBA-CAMARERO mover=' + getComputedStyle(esp.querySelector('.mover')).transform
                + ' visible=' + getComputedStyle(esp).display);
    console.log('PRUEBA-PIERNA izq=' + getComputedStyle(esp.querySelector('.pierna.izq')).transform);
    console.log('PRUEBA-FLASH opacidad=' + fl);
    console.log('PRUEBA-PIZARRA fuente=' + pz.fontSize + ' opacidad=' + pz.opacity);
    console.log('PRUEBA-CARRO transform=' + cr);
    const gb = document.querySelector('.agente[data-id="bartender"]:not(.espejo)');
    let n = gb.nextElementSibling, sig = [];
    for (let i = 0; i < 4 && n; i++) {{
      sig.push((n.getAttribute('class') || n.tagName) + '[' + (n.childElementCount) + ']');
      n = n.nextElementSibling;
    }}
    console.log('PRUEBA-DESPUES ' + sig.join(' | '));
  }}, 900);
}}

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
