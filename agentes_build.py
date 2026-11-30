#!/usr/bin/env python3
"""
agentes_build.py — Genera templates/agentes.html

La «sala de agentes»: un speakeasy de 1920 dibujado en isométrico (SVG puro, sin
imágenes externas) donde los seis agentes trabajan de verdad. La escena escucha
los eventos del panel (/api/ultimo) y se ilumina el agente que toca.

Ejecuta:  python agentes_build.py
"""

from pathlib import Path

OUT = Path(__file__).parent / "templates" / "agentes.html"

TW, TH = 64, 32          # baldosa isométrica (2:1)
OX, OY = 250, 210        # origen de la baldosa (0,0)
NW, ND = 16, 11          # ancho y fondo de la sala en baldosas
WALL_H = 210             # altura de las paredes en píxeles

# Encuadre: la caja que contiene toda la sala, con margen.
X0 = OX - ND * TW / 2 - 26
Y0 = OY - WALL_H - 8
VIEW_W = (NW + ND) * TW / 2 + 52
VIEW_H = (NW + ND) * TH / 2 + WALL_H + 26


# ───────────────────────────── geometría ──────────────────────────────
def iso(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    return (OX + (x - y) * TW / 2, OY + (x + y) * TH / 2 - z)


def pts(ps) -> str:
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in ps)


def poly(ps, fill, opacity=None, stroke=None, extra=""):
    op = f' opacity="{opacity}"' if opacity else ""
    st = f' stroke="{stroke}" stroke-width="1.2"' if stroke else ""
    return f'<polygon points="{pts(ps)}" fill="{fill}"{op}{st} {extra}/>'


def shade(hexcolor: str, factor: float) -> str:
    """Aclara (factor>1) u oscurece (factor<1) un color hex."""
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * factor)))
    return f"#{f(r):02x}{f(g):02x}{f(b):02x}"


def box(x, y, w, d, h, color, z0=0.0, top=None, right=None):
    """Caja isométrica: cara superior + las dos visibles, con sombreado."""
    top = top or shade(color, 1.18)
    right = right or shade(color, 0.72)
    left = shade(color, 0.88)
    p00, p10 = iso(x, y, z0 + h), iso(x + w, y, z0 + h)
    p11, p01 = iso(x + w, y + d, z0 + h), iso(x, y + d, z0 + h)
    b10, b11, b01 = iso(x + w, y, z0), iso(x + w, y + d, z0), iso(x, y + d, z0)
    return (poly([p01, p11, b11, b01], left)            # cara y+
            + poly([p10, p11, b11, b10], right)         # cara x+
            + poly([p00, p10, p11, p01], top))          # tapa


def room_depth(x, y):
    return x + y


# ───────────────────────────── sala ───────────────────────────────────
def floor_svg() -> str:
    out = []
    for i in range(NW):
        for j in range(ND):
            a, b = iso(i, j), iso(i + 1, j)
            c, d = iso(i + 1, j + 1), iso(i, j + 1)
            color = "#342619" if (i + j) % 2 == 0 else "#2C1F15"
            out.append(poly([a, b, c, d], color))
    return "".join(out)


def walls_svg() -> str:
    out = []
    # pared del fondo (y = 0)
    a, b = iso(0, 0, WALL_H), iso(NW, 0, WALL_H)
    c, d = iso(NW, 0, 0), iso(0, 0, 0)
    out.append(poly([a, b, c, d], "#3C2024"))
    # papel pintado: rombos tenues
    for i in range(NW * 2):
        for k in range(6):
            cx, cy = iso(i / 2, 0, 26 + k * 34)
            out.append(poly([(cx, cy - 9), (cx + 13, cy), (cx, cy + 9), (cx - 13, cy)],
                            "#3A1F22", opacity=0.5))
    # zócalo + moldura dorada
    out.append(poly([iso(0, 0, 70), iso(NW, 0, 70), iso(NW, 0, 0), iso(0, 0, 0)], "#3E221C"))
    out.append(poly([iso(0, 0, 73), iso(NW, 0, 73), iso(NW, 0, 68), iso(0, 0, 68)], "#8A6B3E"))

    # pared izquierda (x = 0)
    a, b = iso(0, 0, WALL_H), iso(0, ND, WALL_H)
    c, d = iso(0, ND, 0), iso(0, 0, 0)
    out.append(poly([a, b, c, d], "#341B1E"))
    for j in range(ND * 2):
        for k in range(6):
            cx, cy = iso(0, j / 2, 26 + k * 34)
            out.append(poly([(cx, cy - 9), (cx + 13, cy), (cx, cy + 9), (cx - 13, cy)],
                            "#33191C", opacity=0.45))
    out.append(poly([iso(0, 0, 70), iso(0, ND, 70), iso(0, ND, 0), iso(0, 0, 0)], "#36120F"))
    out.append(poly([iso(0, 0, 73), iso(0, ND, 73), iso(0, ND, 68), iso(0, 0, 68)], "#8A6B3E"))
    return "".join(out)


def neons_svg() -> str:
    """Rótulo de neón pintado sobre la pared del fondo, siguiendo su inclinación."""
    x0, y0 = iso(9.6, 0, 172)
    return (
        f'<g transform="translate({x0:.0f},{y0:.0f}) skewY(26.565)" filter="url(#neonGlow)">'
        f'<text x="0" y="0" font-family="Georgia,serif" font-size="24" letter-spacing="3" '
        f'fill="#FF5A46">CLANDESTINO</text>'
        f'<text x="4" y="24" font-family="Georgia,serif" font-size="14" letter-spacing="7" '
        f'fill="#E9B96E">1920 · SALAMANCA</text></g>'
    )


def secret_door_svg() -> str:
    """Estantería que hace de puerta camuflada en la pared del fondo."""
    x, d = 6.0, 0.30
    out = [box(x, 0.05, 1.9, d, 150, "#4A2E1E")]
    for k in range(4):
        z = 26 + k * 32
        out.append(box(x + 0.05, 0.02, 1.8, 0.06, 4, "#6B4526", z0=z))
        for n in range(5):
            out.append(box(x + 0.15 + n * 0.33, 0.05, 0.10, 0.10, 16 + (n % 3) * 5,
                           "#5C7A4A" if n % 2 else "#7A3B2E", z0=z + 4))
    # tirador de latón
    hx, hy = iso(x + 1.75, 0.06, 96)
    out.append(f'<circle cx="{hx:.0f}" cy="{hy:.0f}" r="4" fill="#C6A05B"/>')
    return "".join(out)


def bar_svg() -> tuple[str, float]:
    """Barra larga contra la pared del fondo: mostrador, rail de latón y botellas."""
    out = []
    bx, by, bw, bd = 1.4, 1.5, 8.6, 1.15

    # cuerpo y tapa del mostrador
    out.append(box(bx, by, bw, bd, 52, "#6B3A22", z0=0))
    out.append(box(bx - 0.05, by - 0.05, bw + 0.1, bd + 0.1, 8, "#7A4629", z0=52,
                   top="#A8643A", right="#57301C"))
    # filo dorado del mostrador
    out.append(poly([iso(bx - 0.05, by + bd + 0.05, 61), iso(bx + bw + 0.05, by + bd + 0.05, 61),
                     iso(bx + bw + 0.05, by + bd + 0.05, 58), iso(bx - 0.05, by + bd + 0.05, 58)],
                    "#C6A05B"))

    # rail de latón para los pies, delante del mostrador
    r0, r1 = iso(bx + 0.2, by + bd + 0.30, 9), iso(bx + bw - 0.2, by + bd + 0.30, 9)
    out.append(f'<path d="M{r0[0]:.0f},{r0[1]:.0f} L{r1[0]:.0f},{r1[1]:.0f}" stroke="#D8B26A" '
               f'stroke-width="6" stroke-linecap="round"/>')
    for t in (0.03, 0.5, 0.97):
        px, py = iso(bx + 0.2 + (bw - 0.4) * t, by + bd + 0.30, 0)
        out.append(f'<path d="M{px:.0f},{py:.0f} L{px:.0f},{py - 10:.0f}" stroke="#8A6B3E" '
                   f'stroke-width="4"/>')

    # estantería retroiluminada en la pared, detrás de la barra
    sx, sy, sw, sd = 1.9, 0.10, 7.6, 0.36
    out.append(box(sx, sy, sw, sd, 156, "#3A2416"))
    out.append(poly([iso(sx + 0.04, sy + 0.40, 152), iso(sx + sw - 0.04, sy + 0.40, 152),
                     iso(sx + sw - 0.04, sy + 0.40, 16), iso(sx + 0.04, sy + 0.40, 16)],
                    "#F0B45A", opacity=0.18))
    for k in range(4):
        z = 24 + k * 33
        out.append(box(sx + 0.02, sy + 0.02, sw - 0.04, sd - 0.04, 4, "#6B4526", z0=z))
        for n in range(int((sw - 0.4) / 0.34)):
            col = ["#48663C", "#7A2F22", "#8A6B3E", "#2F4E5E", "#6B3A55"][(k * 2 + n) % 5]
            alto = 16 + (n * 7 + k * 11) % 10
            bx0 = sx + 0.18 + n * 0.34
            out.append(box(bx0, sy + 0.05, 0.13, 0.20, alto, col, z0=z + 4))
            out.append(box(bx0 + 0.045, sy + 0.09, 0.045, 0.06, 5, col, z0=z + 4 + alto))

    # taburetes delante de la barra
    for t in (0.16, 0.46, 0.76):
        cx, cy = iso(bx + bw * t, by + bd + 0.55, 0)
        out.append(f'<rect x="{cx - 2:.0f}" y="{cy - 26:.0f}" width="4" height="26" fill="#8A6B3E"/>')
        out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 28:.0f}" rx="15" ry="8" fill="#4A1216"/>')
        out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - 30:.0f}" rx="15" ry="8" fill="#6B1D22"/>')

    return "".join(out), by + bd


def lamp_svg(x, y, z=196) -> str:
    """Lámpara de cúpula de esmalte amarillo con su halo de luz."""
    cx, cy = iso(x, y, z)
    gx, gy = iso(x, y, 0)
    return (
        f'<path d="M{cx:.0f},{cy - 60:.0f} L{cx:.0f},{cy - 14:.0f}" stroke="#2B1D12" stroke-width="2"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy - 10:.0f}" rx="17" ry="9" fill="#E8B04F"/>'
        f'<path d="M{cx - 17:.0f},{cy - 10:.0f} Q{cx:.0f},{cy + 6:.0f} {cx + 17:.0f},{cy - 10:.0f} Z" '
        f'fill="#F0C56A"/>'
        f'<ellipse cx="{cx:.0f}" cy="{cy + 1:.0f}" rx="7" ry="3.4" fill="#FFF3D0"/>'
        f'<ellipse cx="{gx:.0f}" cy="{gy:.0f}" rx="195" ry="96" fill="url(#lampPool)" opacity=".5"/>'
    )


def table_svg(x, y, r=0.62, color="#5A3320") -> str:
    """Mesa redonda pequeña (como las del local)."""
    out = [box(x - 0.06, y - 0.06, 0.12, 0.12, 26, "#3E2415")]
    cx, cy = iso(x, y, 28)
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r * TW / 1.32:.0f}" '
               f'ry="{r * TH / 1.32:.0f}" fill="{shade(color, 1.2)}"/>')
    out.append(f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r * TW / 1.32:.0f}" '
               f'ry="{r * TH / 1.32:.0f}" fill="none" stroke="{shade(color, 0.7)}" stroke-width="2"/>')
    return "".join(out)


def chair_svg(x, y, color="#4A2C1A") -> str:
    out = [box(x, y, 0.42, 0.42, 22, color)]
    out.append(box(x, y, 0.42, 0.10, 46, shade(color, 0.85), z0=22))
    return "".join(out)


def desk_svg(x, y, w=1.8, d=0.9, color="#5A3320", prop="") -> str:
    """Mesa de despacho con cajones y lo que tenga encima."""
    out = [box(x + 0.06, y + 0.06, w - 0.12, d - 0.12, 34, shade(color, 0.82))]
    out.append(box(x, y, w, d, 6, "#7A4629", z0=34, top="#8E5432"))
    for k in range(3):
        out.append(box(x + w - 0.55, y + 0.12, 0.42, d - 0.24, 8, "#C6A05B", z0=8 + k * 10))
    return "".join(out) + prop


def typewriter_svg(x, y, z0=0.0) -> str:
    out = [box(x, y, 0.62, 0.46, 10, "#2E2A26", z0=z0),
           box(x + 0.06, y + 0.06, 0.5, 0.2, 6, "#4A453E", z0=z0 + 10)]
    px, py = iso(x + 0.3, y + 0.02, z0 + 18)
    out.append(f'<rect x="{px - 12:.0f}" y="{py - 16:.0f}" width="24" height="16" rx="1" fill="#EDE3CC"/>')
    return "".join(out)


def tripod_camera_svg(x, y) -> str:
    cx, cy = iso(x, y, 0)
    out = [f'<path d="M{cx:.0f},{cy - 46:.0f} L{cx - 22:.0f},{cy:.0f}" stroke="#2B1D12" stroke-width="3"/>',
           f'<path d="M{cx:.0f},{cy - 46:.0f} L{cx + 22:.0f},{cy:.0f}" stroke="#2B1D12" stroke-width="3"/>',
           f'<path d="M{cx:.0f},{cy - 46:.0f} L{cx:.0f},{cy + 2:.0f}" stroke="#2B1D12" stroke-width="3"/>']
    out.append(box(x - 0.28, y - 0.2, 0.56, 0.4, 20, "#1E1A16"))
    tx, ty = iso(x, y + 0.2, 18)
    out.append(f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="7" fill="#3A3630" stroke="#C6A05B" stroke-width="1.5"/>')
    return "".join(out)


def shelf_board_svg(x, y, w=2.4) -> str:
    """Pizarra colgada de la pared del fondo."""
    out = [box(x, 0.05, w, 0.12, 96, "#3B2618")]
    out.append(poly([iso(x + 0.06, 0.03, 92), iso(x + w - 0.06, 0.03, 92),
                     iso(x + w - 0.06, 0.03, 8), iso(x + 0.06, 0.03, 8)], "#22331F"))
    for k in range(3):
        cxp, cyp = iso(x + 0.3, 0.02, 70 - k * 22)
        out.append(f'<rect x="{cxp:.0f}" y="{cyp:.0f}" width="{60 - k * 12}" height="4" '
                   f'fill="#CBBFA0" opacity=".55"/>')
    return "".join(out)


def barrel_svg(x, y) -> str:
    out = [box(x, y, 0.8, 0.8, 52, "#5A3B22")]
    for z in (14, 30, 44):
        out.append(box(x - 0.02, y - 0.02, 0.84, 0.84, 4, "#3A3A38", z0=z))
    return "".join(out)


def cabinet_svg(x, y) -> str:
    out = [box(x, y, 0.7, 0.7, 96, "#3E3A36")]
    for k in range(4):
        out.append(box(x + 0.08, y + 0.06, 0.54, 0.06, 18, "#4E4A44", z0=10 + k * 21))
    return "".join(out)


def frame_svg() -> str:
    """Cuadro con marco dorado en la pared izquierda."""
    out = []
    for (y0, alto, ancho) in ((3.6, 54, 0.05), (7.4, 44, 0.05)):
        a, b = iso(0.02, y0, 118), iso(0.02, y0 + ancho, 118)
        c, d = iso(0.02, y0 + ancho, 118 - alto), iso(0.02, y0, 118 - alto)
        out.append(poly([a, b, c, d], "#8A6B3E"))
        a, b = iso(0.03, y0 + ancho * 0.12, 114), iso(0.03, y0 + ancho * 0.88, 114)
        c, d = iso(0.03, y0 + ancho * 0.88, 114 - alto * 0.82), iso(0.03, y0 + ancho * 0.12, 114 - alto * 0.82)
        out.append(poly([a, b, c, d], "#2B2A22"))
    return "".join(out)


def rug_svg() -> str:
    a, b = iso(4.4, 5.2), iso(9.6, 5.2)
    c, d = iso(9.6, 9.4), iso(4.4, 9.4)
    return (poly([a, b, c, d], "#3A1418", opacity=0.85)
            + poly([iso(4.7, 5.5), iso(9.3, 5.5), iso(9.3, 9.1), iso(4.7, 9.1)],
                   "#4A1A1E", opacity=0.8))


# ───────────────────────────── agentes ────────────────────────────────
# Rejilla de 12×22 píxeles. '.' = transparente.
HATS = {
    # fila 0        fila 1        fila 2        fila 3  (ala/copa)
    "fedora": ["...oooooo...", "..ohhhhhho..", ".ohhhhhhhho.", ".oHHHHHHHHo."],
    "beret":  ["....oooo....", "...ohhhho...", "..ohhhhhho..", ".oHHHHHHHHo."],
    "hair":   ["...oooooo...", "..ohhhhhho..", ".ohhhhhhhho.", "..oHHHHHHo.."],
    "cap":    ["...oooooo...", "..ohhhhhho..", "..oHHHHHHo..", "...oHHHHo..."],
}

# filas 4-21: cara, cuello, chaqueta, pantalón y zapatos
CUERPO = [
    "..osssssso..",
    "..osssssso..",
    "..osksskso..",   # ojos
    "..osssssso..",
    "...osssso...",
    "....oooo....",
    "..ocwwwwco..",   # cuello de la camisa
    ".occcccccco.",   # hombros de la chaqueta
    ".occwwwwcco.",   # camisa asomando
    ".occwaawcco.",   # corbata
    ".occwwwwcco.",
    "..occcccco..",
    "..oppppppo..",
    "..oppppppo..",
    "..opppoppo..",
    "..opppoppo..",
    "..okoookoo..",
    "..okoookoo..",
]
BODY = HATS["fedora"] + CUERPO

PALETTE = {
    "o": "#140F0A", "s": "#E4B48A", "k": "#1A120A", "w": "#EFE6D2",
    "c": "#2E3A46", "p": "#241C15", "h": "#4A3423", "H": "#2E2015", "a": "#C6A05B",
    "g": "#D9C48A",
}


def sprite_svg(cols: dict, scale: float = 3.0, flip: bool = False,
               hat: str = "fedora", gafas: bool = False) -> str:
    """Convierte la rejilla en rectángulos de color (pixel art de verdad)."""
    filas = list(HATS[hat]) + list(CUERPO)
    if gafas:
        filas[5] = "..ogkggkgo.."
    pal = dict(PALETTE)
    pal.update(cols)
    rects = []
    for yy, row in enumerate(filas):
        for xx, ch in enumerate(row):
            if ch == "." or ch not in pal:
                continue
            rects.append(f'<rect x="{xx * scale:.1f}" y="{yy * scale:.1f}" '
                         f'width="{scale:.1f}" height="{scale:.1f}" fill="{pal[ch]}"/>')
    w = len(filas[0]) * scale
    h = len(filas) * scale
    tx = f'translate({-w / 2:.0f},{-h:.0f})'
    if flip:
        tx = f'translate({w / 2:.0f},{-h:.0f}) scale(-1,1)'
    return f'<g transform="{tx}">' + "".join(rects) + "</g>"


AGENTS = [
    dict(id="investigador", nombre="EL INVESTIGADOR", x=3.35, y=2.45, flip=False,
         cols=dict(h="#7A6440", H="#54442A", c="#4A4232", p="#2E2A22"), hat="fedora",
         papel="La carta, la historia del local y lo que se dijo de él.",
         detalle="PISTAS"),
    dict(id="bartender", nombre="EL BARTENDER", x=5.1, y=0.95, flip=False,
         cols=dict(h="#2E2015", H="#1F150E", c="#7A2B2B", w="#F6EFDF", a="#8A2B2B",
                   p="#1A1510"), hat="hair",
         papel="Prepara el cóctel y se lo pasa al ilustrador para la foto.",
         detalle="SHAKER"),
    dict(id="redactor", nombre="EL REDACTOR", x=9.55, y=4.55, flip=False,
         cols=dict(h="#4A4030", H="#2E2718", c="#39414A", p="#231E18"), hat="fedora",
         papel="Escribe los textos y el pie bilingüe.",
         detalle="MÁQUINA"),
    dict(id="ilustrador", nombre="EL ILUSTRADOR", x=4.55, y=6.6, flip=False,
         cols=dict(h="#33512F", H="#243A22", c="#6B5A32", p="#2A2418"), hat="beret",
         papel="Hace las fotos del cóctel con luz de tungsteno.",
         detalle="CÁMARA"),
    dict(id="montador", nombre="EL MONTADOR", x=12.95, y=4.70, flip=False,
         cols=dict(h="#4E3A2E", H="#332420", c="#41304A", p="#241C1A"), hat="cap",
         papel="Monta los slides, la tipografía y el ZIP.",
         detalle="TIJERAS"),
    dict(id="profesor", nombre="EL PROFESOR", x=12.4, y=1.75, flip=False,
         cols=dict(h="#6B6355", H="#453F35", c="#4A4438", p="#2A2620"), hat="cap",
         papel="Corrige el carrusel y pone nota sobre 10.", detalle="PIZARRA",
         gafas=True),
]

PROPS = {
    # el papel del investigador, sobre la mesa redonda (28 de alto)
    "investigador": lambda x, y: box(x - 0.52, y + 0.02, 0.34, 0.26, 3, "#EDE3CC", z0=36),
    # el shaker, sobre el mostrador (60 de alto)
    "bartender": lambda x, y: box(x - 0.08, y + 0.75, 0.18, 0.18, 17, "#C3C7CB", z0=60),
    "redactor": lambda x, y: typewriter_svg(x - 0.30, y - 0.10, z0=40),
    "ilustrador": lambda x, y: tripod_camera_svg(x + 0.95, y + 0.25),
    "montador": lambda x, y: box(x - 0.42, y + 0.10, 0.36, 0.28, 7, "#2E2A26", z0=40),
    "profesor": lambda x, y: "",
}


def agents_svg() -> tuple[str, list[dict]]:
    """Dibuja a los agentes y devuelve sus coordenadas para las etiquetas HTML."""
    drawn, anchorsk = [], []
    for a in AGENTS:
        sx, sy = iso(a["x"], a["y"], 0)
        # sombra en el suelo
        shadow = (f'<ellipse cx="{sx:.0f}" cy="{sy:.0f}" rx="19" ry="9" '
                  f'fill="#000" opacity=".42"/>')
        cuerpo = sprite_svg(a["cols"], 5.0, a["flip"],
                            a.get("hat", "fedora"), a.get("gafas", False))
        drawn.append(
            f'<g class="agente" data-id="{a["id"]}" transform="translate({sx:.0f},{sy:.0f})">'
            f'{shadow}'
            f'<g class="cuerpo">{cuerpo}</g>'
            f'<g class="aura"><ellipse cx="0" cy="-30" rx="34" ry="46" fill="#F0B45A" opacity="0"/></g>'
            f'</g>'
        )
        drawn.append(PROPS[a["id"]](a["x"], a["y"]))
        anchorsk.append(dict(id=a["id"], sx=round(sx), sy=round(sy, 1),
                             nombre=a["nombre"], papel=a["papel"], detalle=a["detalle"]))
    return "".join(drawn), anchorsk


def scene_svg() -> tuple[str, list[dict]]:
    objs = []  # (profundidad, svg)
    objs.append((0, floor_svg()))
    objs.append((0, rug_svg()))

    agents_markup, anchors = agents_svg()

    # mobiliario por profundidad
    objs.append((room_depth(2.1, 1.0), bar_svg()[0]))
    objs.append((room_depth(6.0, 0.3), secret_door_svg()))
    objs.append((room_depth(12.4, 0.2), shelf_board_svg(12.4, 0, 2.6)))
    objs.append((room_depth(6.0, 2.4), table_svg(3.5, 3.35) + chair_svg(4.1, 3.85) + chair_svg(2.85, 3.85)))
    objs.append((room_depth(8.6, 5.2), desk_svg(8.6, 5.2, 1.9, 0.95)))
    objs.append((room_depth(12.0, 5.2), desk_svg(12.0, 5.2, 1.9, 0.95)))
    objs.append((room_depth(14.4, 3.8), cabinet_svg(14.4, 3.8)))
    objs.append((room_depth(2.2, 8.9), barrel_svg(2.2, 8.9)))
    objs.append((room_depth(4.4, 8.4), table_svg(5.2, 8.7, 0.5)))
    objs.append((room_depth(7.4, 6.9), table_svg(7.7, 7.3, 0.58) + chair_svg(7.0, 7.9)
                 + chair_svg(8.4, 7.9)))
    objs.append((room_depth(10.6, 8.6), table_svg(10.9, 8.9, 0.58) + chair_svg(10.2, 9.5)))
    objs.append((0.1, frame_svg()))
    objs.append((room_depth(99, 99), agents_markup))

    objs.sort(key=lambda t: t[0])
    cuerpo = "".join(s for _, s in objs)

    luces = (lamp_svg(3.0, 2.2) + lamp_svg(6.2, 3.6) + lamp_svg(9.6, 3.2)
             + lamp_svg(13.0, 3.4) + lamp_svg(4.9, 8.2))
    return cuerpo, anchors, luces


# ───────────────────────────── página ─────────────────────────────────
def build() -> None:
    cuerpo, anchors, luces = scene_svg()

    etiquetas = "".join(
        f'<div class="et" data-id="{a["id"]}" '
        f'data-x="{(a["sx"] - X0) / VIEW_W * 100:.2f}" '
        f'data-y="{(a["sy"] - Y0 - (150 if i % 2 == 0 else 196)) / VIEW_H * 100:.2f}" '
        f'style="left:{(a["sx"] - X0) / VIEW_W * 100:.2f}%; '
        f'top:{(a["sy"] - Y0 - (150 if i % 2 == 0 else 196)) / VIEW_H * 100:.2f}%">'
        f'<span class="nom">{a["nombre"]}</span>'
        f'<span class="estado">esperando</span></div>'
        for i, a in enumerate(anchors)
    )

    ficha = "".join(
        f'<div class="ficha" data-id="{a["id"]}"><b>{a["nombre"]}</b>'
        f'<span>{a["papel"]}</span></div>'
        for i, a in enumerate(anchors)
    )

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>La sala de agentes · Clandestino 1920</title>
<style>
  *{{box-sizing:border-box}}
  html,body{{margin:0;height:100%;overflow:hidden;background:radial-gradient(ellipse at 46% 52%,#241608 0%,#120C07 45%,#070504 100%);
    font-family:Georgia,'Times New Roman',serif;color:#EFE6D2}}
  #esc{{position:absolute;inset:0;display:grid;place-items:center}}
  #lienzo{{position:relative;
    width:min(100vw,calc(100vh * {VIEW_W / VIEW_H:.4f}));
    height:min(100vh,calc(100vw / {VIEW_W / VIEW_H:.4f}))}}
  svg{{width:100%;height:100%;display:block}}

  /* ── etiquetas sobre cada agente ── */
  .et{{position:absolute;transform:translate(-50%,-100%);text-align:center;
    pointer-events:none;transition:opacity .25s;z-index:5}}
  .et .nom{{display:inline-block;font-size:9.5px;letter-spacing:1.1px;color:#E9DFC6;
    white-space:nowrap;background:rgba(8,10,8,.72);border:1px solid rgba(198,160,91,.45);
    border-radius:9px;padding:2px 7px}}
  .et .estado{{display:none;margin-top:3px;font-size:10px;letter-spacing:1.4px;
    color:#F0B45A;text-shadow:0 0 10px #000}}
  .et.activa .nom{{color:#FFD98A}}
  .et.activa .estado{{display:block;animation:parp 1.1s infinite}}
  .et.activa .estado::before{{content:'▸ '}}
  @keyframes parp{{50%{{opacity:.35}}}}

  /* ── animaciones de los agentes ── */
  .agente .cuerpo{{animation:resp 3.2s ease-in-out infinite;transform-origin:bottom center}}
  @keyframes resp{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-1.6px)}}}}
  .agente.activa .cuerpo{{animation:trabaja .42s steps(2,end) infinite}}
  @keyframes trabaja{{0%{{transform:translateY(0)}}50%{{transform:translateY(-2.6px)}}100%{{transform:translateY(0)}}}}
  .agente.activa .aura ellipse{{opacity:.16;animation:aura 1.6s ease-in-out infinite}}
  @keyframes aura{{0%,100%{{opacity:.10}}50%{{opacity:.26}}}}
  .agente{{transition:filter .3s}}
  .agente.activa{{filter:drop-shadow(0 0 10px #F0B45A)}}

  /* ── burbuja de diálogo ── */
  #burbuja{{position:absolute;max-width:330px;padding:10px 14px;background:rgba(12,22,14,.94);
    border:2px solid #6E8A5A;border-radius:10px;font-family:Consolas,monospace;font-size:11.5px;
    line-height:1.45;color:#DFF0D2;opacity:0;transition:opacity .25s,transform .25s;
    transform:translate(-50%,6px);pointer-events:none;z-index:9;
    box-shadow:0 10px 26px rgba(0,0,0,.65)}}
  #burbuja.on{{opacity:1;transform:translate(-50%,0)}}
  #burbuja .cab{{color:#F0B45A;font-size:10.5px;letter-spacing:.6px;margin-bottom:4px}}
  #burbuja .puntos::after{{content:'▋';animation:cur .9s steps(2) infinite;color:#8FBF6E}}
  @keyframes cur{{50%{{opacity:0}}}}

  /* ── HUD ── */
  .hud{{position:absolute;background:rgba(10,14,10,.86);border:2px solid #4E5C44;
    border-radius:6px;padding:12px 16px;font-family:Consolas,monospace;z-index:8;
    box-shadow:0 10px 30px rgba(0,0,0,.6)}}
  #hud{{left:36px;top:28px;min-width:250px}}
  #hud h1{{margin:0 0 8px;font-size:13px;letter-spacing:3px;color:#F0B45A;font-weight:normal}}
  #hud .lin{{font-size:11px;color:#BFD3AE;letter-spacing:.5px;margin:3px 0}}
  #hud .lin b{{color:#EFE6D2;font-weight:normal}}
  #tablero{{right:36px;bottom:32px;min-width:230px}}
  #tablero .t{{font-size:10.5px;letter-spacing:2px;color:#8FBF6E;margin-bottom:8px}}
  #tablero .k{{display:flex;justify-content:space-between;font-size:11.5px;margin:4px 0;
    color:#BFD3AE;letter-spacing:.5px}}
  #tablero .k b{{color:#F0B45A;font-weight:normal}}
  #placa{{left:36px;bottom:32px;max-width:330px;border-color:#5A4A32}}
  #placa b{{display:block;font-size:11.5px;letter-spacing:2px;color:#E9B96E;margin-bottom:6px}}
  #placa span{{font-size:11px;color:#CBBFA0;line-height:1.5}}

  #controles{{position:absolute;right:36px;top:28px;display:flex;gap:8px;z-index:9}}
  button{{font-family:Consolas,monospace;font-size:11px;letter-spacing:1px;
    background:rgba(16,22,16,.9);color:#DFF0D2;border:1.5px solid #56684A;
    border-radius:5px;padding:8px 13px;cursor:pointer;transition:.15s}}
  button:hover{{border-color:#F0B45A;color:#FFD98A}}
  button.on{{background:#F0B45A;color:#141008;border-color:#F0B45A}}

  /* viñeta y calor de las lámparas */
  #ambiente{{position:absolute;inset:0;pointer-events:none;z-index:6;
    background:radial-gradient(ellipse at 50% 44%,rgba(240,180,90,.10),transparent 62%),
               radial-gradient(ellipse at 50% 50%,transparent 42%,rgba(0,0,0,.72) 100%)}}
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
  profesor:     {{nombre:'EL PROFESOR',     papel:'Revisa el carrusel y le pone nota sobre 10.'}}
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
    const px = Math.min(parseFloat(sx.dataset.x) + 11, 70);
    const py = Math.max(parseFloat(sx.dataset.y) - 5, 16);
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

/* ── escucha al panel real ── */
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

/* ── simulación para la demo (sin generar nada) ── */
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
</script>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print(f"✅ {OUT}  ({len(html) / 1024:.0f} KB)  ·  {len(anchors)} agentes")


if __name__ == "__main__":
    build()
