#!/usr/bin/env python3
"""
crear_pdf_demo.py — arma el PDF de entrega con las capturas de la demo.

    .\.venv\Scripts\python.exe crear_pdf_demo.py

Lee las imágenes de CapturasPDF/ y escribe DEMO_clandestino1920.pdf.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer)

ROOT = Path(__file__).parent
CAPTURAS = ROOT / "CapturasPDF"
SALIDA = ROOT / "DEMO_clandestino1920.pdf"

NEGRO = colors.HexColor("#171310")
ORO = colors.HexColor("#8C6B35")
GRIS = colors.HexColor("#6E665C")
CREMA = colors.HexColor("#F7F2E9")

ANCHO_UTIL = A4[0] - 4 * cm
ANCHO_IMG = ANCHO_UTIL


# ── estilos ────────────────────────────────────────────────────────────────
def estilos() -> dict[str, ParagraphStyle]:
    return {
        "titulo": ParagraphStyle("titulo", fontName="Times-Bold", fontSize=30,
                                 leading=36, textColor=NEGRO, alignment=TA_CENTER),
        "sub": ParagraphStyle("sub", fontName="Times-Italic", fontSize=13,
                              leading=18, textColor=ORO, alignment=TA_CENTER),
        "h2": ParagraphStyle("h2", fontName="Times-Bold", fontSize=15, leading=20,
                             textColor=NEGRO, spaceBefore=6, spaceAfter=6),
        "cuerpo": ParagraphStyle("cuerpo", fontName="Helvetica", fontSize=9.8,
                                  leading=15, textColor=NEGRO, alignment=TA_JUSTIFY),
        "pie": ParagraphStyle("pie", fontName="Helvetica-Oblique", fontSize=8.6,
                              leading=12, textColor=GRIS, spaceBefore=2),
        "paso": ParagraphStyle("paso", fontName="Helvetica", fontSize=9.8,
                                leading=15, textColor=NEGRO, leftIndent=10),
        "autor": ParagraphStyle("autor", fontName="Helvetica", fontSize=10,
                                 leading=15, textColor=GRIS, alignment=TA_CENTER),
    }


def imagen(nombre: str) -> Image:
    """Escala la captura al ancho útil midiendo el archivo con PIL."""
    from PIL import Image as PILImage
    ruta = CAPTURAS / nombre
    ancho_px, alto_px = PILImage.open(ruta).size
    ancho = ANCHO_IMG
    alto = ancho * alto_px / ancho_px
    # que ninguna captura se salga de la página
    maximo = A4[1] - 8 * cm
    if alto > maximo:
        alto = maximo
        ancho = alto * ancho_px / alto_px
    return Image(str(ruta), width=ancho, height=alto)


def foto(e: dict, nombre: str, pie: str) -> list:
    return [Spacer(1, 4), imagen(nombre), Paragraph(pie, e["pie"]), Spacer(1, 8)]


# ── cabecera y pie de página ──────────────────────────────────────────────
def adorno(canvas, doc) -> None:
    canvas.saveState()
    ancho, alto = A4
    if doc.page > 1:
        canvas.setStrokeColor(colors.HexColor("#D8D0C2"))
        canvas.setLineWidth(0.5)
        canvas.line(2 * cm, alto - 1.55 * cm, ancho - 2 * cm, alto - 1.55 * cm)
        canvas.setFont("Times-Bold", 8.5)
        canvas.setFillColor(ORO)
        canvas.drawString(2 * cm, alto - 1.35 * cm, "CLANDESTINO 1920")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GRIS)
        canvas.drawRightString(ancho - 2 * cm, alto - 1.35 * cm,
                               "Demo del sistema de contenido")
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GRIS)
    canvas.drawCentredString(ancho / 2, 1.1 * cm,
                             "Jorge Borgana Rodríguez · bootcamp de IA para la digitalización · EOI")
    canvas.restoreState()


def main() -> int:
    e = estilos()
    story: list = []

    # ── portada ──────────────────────────────────────────────────────────
    story += [Spacer(1, 4.2 * cm),
              Paragraph("CLANDESTINO 1920", e["titulo"]),
              Spacer(1, 10),
              Paragraph("Estudio de contenido · Calle Zamora 66, Salamanca", e["sub"]),
              Spacer(1, 26)]
    story += [Paragraph(
        "Demostración de un sistema de agentes de inteligencia artificial que escribe, "
        "fotografía y maqueta el carrusel de Instagram del bar a partir de su carta real.",
        ParagraphStyle("entrada", parent=e["cuerpo"], alignment=TA_CENTER,
                       fontSize=10.5, leading=17))]
    story += [Spacer(1, 4.6 * cm),
              Paragraph("Realizado por", e["autor"]),
              Paragraph("Jorge Borgana Rodríguez", ParagraphStyle(
                  "firma", parent=e["autor"], fontName="Times-Bold",
                  fontSize=13, leading=18, textColor=NEGRO)),
              Paragraph("Alumno del bootcamp de IA para la digitalización — EOI", e["autor"]),
              Paragraph("Diciembre de 2026", e["autor"]),
              PageBreak()]

    # ── 1. el panel ─────────────────────────────────────────────────────
    story += [Paragraph("1 · La demo, en dos minutos", e["h2"]),
              Paragraph(
                  "La carta del bar tiene 130 referencias. Se elige un cóctel, se marca qué se "
                  "quiere conseguir con la publicación y cuántas fotos se quieren, y se pulsa "
                  "«Generar carrusel». El resto lo hacen los agentes.", e["cuerpo"]),
              Spacer(1, 4),
              Paragraph("1. Se busca el cóctel en la carta.", e["paso"]),
              Paragraph("2. Se marca el objetivo: vender, educar, entretener, anunciar o fidelizar. "
                        "Cada uno cambia el tono y la estructura del carrusel.", e["paso"]),
              Paragraph("3. Se eligen de 3 a 6 fotos. No más, porque en Instagram no aportan.", e["paso"]),
              Spacer(1, 8)]
    story += foto(e, "ImagenGeneralCarta.png",
                  "El panel de la demo: a la izquierda, la carta real del bar con sus precios; "
                  "a la derecha, el estudio donde se lanza el encargo.")

    # ── 2. los agentes ──────────────────────────────────────────────────
    story += [PageBreak(),
              Paragraph("2 · Los seis agentes, trabajando", e["h2"]),
              Paragraph(
                  "La demo no es una caja negra: mientras se genera el carrusel se ve el bar con "
                  "los seis agentes en su sitio. El investigador lee la carta, el bartender prepara "
                  "el cóctel y lo sirve en la mesa, el ilustrador le hace las fotos, el redactor "
                  "escribe el post, el montador compone las imágenes y el profesor pone la nota.",
                  e["cuerpo"]),
              Spacer(1, 6)]
    story += foto(e, "Agentes.png",
                  "La sala: barra, estantería de botellas, neón del bar y el despacho del profesor. "
                  "Cada agente dice lo que está haciendo.")

    story += [Spacer(1, 10),
              Paragraph("3 · La nota del profesor", e["h2"]),
              Paragraph(
                  "El último agente evalúa el resultado como lo haría un docente: puntúa de 0 a 10 "
                  "la voz de marca, la claridad, el gancho, el precio y los alérgenos, y la llamada "
                  "a la acción. Si algo falla, el sistema lo corrige y vuelve a intentarlo.",
                  e["cuerpo"]),
              Spacer(1, 6)]
    story += foto(e, "NotaProfesor.png",
                  "Informe del profesor: 8,4 sobre 10, con la puntuación de cada criterio y un "
                  "comentario escrito. Abajo, el botón para abrir el carrusel.")

    # ── 4. el carrusel ──────────────────────────────────────────────────
    story += [PageBreak(),
              Paragraph("4 · El carrusel que sale", e["h2"]),
              Paragraph(
                  "Tres fotos, un titular y una frase por imagen, más el pie de foto bilingüe "
                  "(español e inglés) con tres etiquetas fijas. Las fotos no son de archivo: las "
                  "genera el ilustrador usando fotos reales del local como referencia, y el cóctel "
                  "es el mismo en todas, con el mismo vaso y el mismo color.",
                  e["cuerpo"]),
              Spacer(1, 6)]
    story += foto(e, "Slide1.png",
                  "Portada: el Daiquiri en la barra, bajo la lámpara, con un dato histórico como "
                  "gancho y la invitación a deslizar.")
    story += foto(e, "Slide2.png",
                  "Segunda imagen: las manos del barman y el porqué de los ingredientes. "
                  "Mismo vaso, misma bebida, otro plano.")
    story += foto(e, "Slide3.png",
                  "Cierre: el cóctel en la mesa, con la vela y el sillón de terciopelo, "
                  "y una llamada a probarlo.")

    # ── 5. cómo funciona ───────────────────────────────────────────────
    story += [Spacer(1, 12),
              Paragraph("5 · Cómo funciona por dentro", e["h2"]),
              Spacer(1, 4)]
    for linea in [
        "<b>Nada se inventa.</b> La carta del bar se convierte en una base de conocimiento "
        "consultable, y los textos salen de ahí: ingredientes, historia del local y estilo "
        "de la casa.",
        "<b>Un modelo de lenguaje</b> escribe los titulares, las frases de cada imagen y el pie "
        "bilingüe; el programa añade la raya y las tres etiquetas para que no se dupliquen.",
        "<b>Un modelo de imagen</b> dibuja las fotos con las fotos reales del bar como referencia "
        "de luz y materiales, y una ficha técnica del cóctel (vaso, color, garnish, hielo) que "
        "se repite en cada encargo para que no cambie la bebida.",
        "<b>El montaje es automático</b>: numeración, texto sobre la foto, carpeta ordenada "
        "y ZIP listo para subir.",
        "<b>El profesor cierra el círculo</b>: puntúa el resultado y, si algo no cuadra, "
        "el sistema lo rehace antes de entregarlo.",
    ]:
        story += [Paragraph(linea, ParagraphStyle("bul", parent=e["cuerpo"], leftIndent=12,
                                                 spaceAfter=8))]

    story += [Spacer(1, 14),
              Paragraph("Qué se puede ver en la web", e["h2"]),
              Paragraph(
                  "La presentación del proyecto, la galería con todos los carruseles generados "
                  "hasta hoy y la sala de los agentes están publicadas en "
                  "<b>clandestino1920.vercel.app</b>. La generación en vivo corre en el "
                  "ordenador del autor, porque necesita los modelos de IA y las claves de acceso.",
                  e["cuerpo"])]

    doc = SimpleDocTemplate(
        str(SALIDA), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2.4 * cm, bottomMargin=2 * cm,
        title="Clandestino 1920 — Demo del sistema de contenido",
        author="Jorge Borgana Rodríguez",
        subject="Bootcamp de IA para la digitalización · EOI",
    )
    doc.build(story, onFirstPage=adorno, onLaterPages=adorno)
    print(f"✅ {SALIDA}  ({SALIDA.stat().st_size / 1024:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
