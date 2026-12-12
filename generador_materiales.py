"""
generador_materiales.py
-----------------------
Genera los PDF de DEMOSTRACIÓN de MaterialListo con reportlab.

Todos los materiales son de autoría propia (Jerson Chris Cossio Cortez)
y se publican con licencia CC BY 4.0. No se usan imágenes ni textos de
terceros: los dibujos se trazan con figuras geométricas simples, en
blanco y negro, para ahorrar tinta.
"""

import random

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

ANCHO, ALTO = A4
MARGEN = 2 * cm
AUTOR = "Jerson Chris Cossio Cortez"
LICENCIA = "CC BY 4.0"


# ------------------------------------------------------------------
# Piezas comunes
# ------------------------------------------------------------------
def _encabezado(c, titulo, indicacion):
    """Título, indicación y campos de nombre/fecha (comunes a todas las fichas)."""
    c.setFont("Helvetica-Bold", 18)
    c.drawString(MARGEN, ALTO - 2.3 * cm, titulo)
    c.setFont("Helvetica", 11)
    c.drawString(MARGEN, ALTO - 3.1 * cm, indicacion)
    c.drawString(MARGEN, ALTO - 4.0 * cm, "Nombre: ________________________________")
    c.drawString(ANCHO - 7 * cm, ALTO - 4.0 * cm, "Fecha: ____________")
    c.setLineWidth(1)
    c.line(MARGEN, ALTO - 4.4 * cm, ANCHO - MARGEN, ALTO - 4.4 * cm)
    return ALTO - 5.4 * cm  # altura donde empieza el contenido


def _pie(c):
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(MARGEN, 1.2 * cm, f"MaterialListo · Autor: {AUTOR} · Licencia {LICENCIA}")


def _nuevo(ruta):
    c = canvas.Canvas(ruta, pagesize=A4)
    c.setTitle("MaterialListo")
    c.setAuthor(AUTOR)
    return c


# ------------------------------------------------------------------
# Sopa de letras
# ------------------------------------------------------------------
def sopa_letras(ruta, titulo, palabras, tamano=12, semilla=1):
    """Sopa de letras: palabras en horizontal, vertical y diagonal."""
    rnd = random.Random(semilla)
    grilla = [["" for _ in range(tamano)] for _ in range(tamano)]
    direcciones = [(0, 1), (1, 0), (1, 1)]

    for palabra in palabras:
        for _ in range(500):
            df, dc = rnd.choice(direcciones)
            fila = rnd.randint(0, tamano - 1 - df * (len(palabra) - 1))
            col = rnd.randint(0, tamano - 1 - dc * (len(palabra) - 1))
            celdas = [(fila + df * i, col + dc * i) for i in range(len(palabra))]
            if all(grilla[f][k] in ("", palabra[i]) for i, (f, k) in enumerate(celdas)):
                for i, (f, k) in enumerate(celdas):
                    grilla[f][k] = palabra[i]
                break

    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for f in range(tamano):
        for k in range(tamano):
            if not grilla[f][k]:
                grilla[f][k] = rnd.choice(letras)

    c = _nuevo(ruta)
    y = _encabezado(c, titulo, "Encuentra y encierra las palabras de la lista.")
    celda = 1.1 * cm
    x0 = (ANCHO - celda * tamano) / 2
    c.setFont("Helvetica-Bold", 15)
    for f in range(tamano):
        for k in range(tamano):
            cx = x0 + k * celda + celda / 2
            cy = y - f * celda - celda * 0.7
            c.drawCentredString(cx, cy, grilla[f][k])
    c.rect(x0 - 0.2 * cm, y - celda * tamano - 0.2 * cm, celda * tamano + 0.4 * cm, celda * tamano + 0.4 * cm)

    y_lista = y - celda * tamano - 1.4 * cm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(MARGEN, y_lista, "Palabras:")
    c.setFont("Helvetica", 12)
    for i, palabra in enumerate(palabras):
        col, fila = i % 4, i // 4
        c.rect(MARGEN + col * 4.3 * cm, y_lista - 0.95 * cm - fila * 0.8 * cm, 0.35 * cm, 0.35 * cm)
        c.drawString(MARGEN + col * 4.3 * cm + 0.55 * cm, y_lista - 0.9 * cm - fila * 0.8 * cm, palabra)
    _pie(c)
    c.save()


# ------------------------------------------------------------------
# Ficha para completar
# ------------------------------------------------------------------
def completar(ruta, titulo, indicacion, items, recuadro=False):
    """Lista de ejercicios con espacios para completar."""
    c = _nuevo(ruta)
    y = _encabezado(c, titulo, indicacion)
    c.setFont("Helvetica", 14)
    for i, texto in enumerate(items, start=1):
        c.drawString(MARGEN, y, f"{i}.  {texto}")
        if recuadro:
            c.rect(ANCHO - MARGEN - 2.2 * cm, y - 0.35 * cm, 2 * cm, 1.1 * cm)
        y -= 1.9 * cm
        if y < 3 * cm:
            _pie(c)
            c.showPage()
            c.setFont("Helvetica", 14)
            y = ALTO - 2.5 * cm
    _pie(c)
    c.save()


# ------------------------------------------------------------------
# Une con flechas
# ------------------------------------------------------------------
def unir(ruta, titulo, pares, semilla=3):
    """Dos columnas desordenadas para unir con líneas."""
    rnd = random.Random(semilla)
    derecha = [b for _, b in pares]
    rnd.shuffle(derecha)
    c = _nuevo(ruta)
    y = _encabezado(c, titulo, "Une con una línea cada elemento con su pareja.")
    c.setFont("Helvetica", 14)
    for i, (izq, _) in enumerate(pares):
        yy = y - i * 2.2 * cm
        c.drawString(MARGEN, yy, izq)
        c.circle(MARGEN + 4.5 * cm, yy + 0.15 * cm, 0.15 * cm, fill=1)
        c.circle(ANCHO / 2 + 0.5 * cm, yy + 0.15 * cm, 0.15 * cm, fill=1)
        c.drawString(ANCHO / 2 + 1.1 * cm, yy, derecha[i])
    _pie(c)
    c.save()


# ------------------------------------------------------------------
# Tarjetas para recortar (juegos de memoria, dominó, bingo, preguntas)
# ------------------------------------------------------------------
def tarjetas(ruta, titulo, indicacion, textos, columnas=3, alto_tarjeta=3.2 * cm):
    """Tarjetas con línea de corte punteada."""
    c = _nuevo(ruta)
    y = _encabezado(c, titulo, indicacion)
    ancho_t = (ANCHO - 2 * MARGEN) / columnas
    c.setDash(4, 3)
    for i, texto in enumerate(textos):
        col, fila = i % columnas, i // columnas
        x = MARGEN + col * ancho_t
        yy = y - (fila + 1) * alto_tarjeta
        if yy < 2 * cm:
            break
        c.setDash(4, 3)
        c.rect(x, yy, ancho_t, alto_tarjeta)
        c.setDash()
        lineas = texto.split("\n")
        tam = 22 if len(texto) <= 6 else 13
        c.setFont("Helvetica-Bold", tam)
        base = yy + alto_tarjeta / 2 + (len(lineas) - 1) * tam * 0.35
        for j, linea in enumerate(lineas):
            c.drawCentredString(x + ancho_t / 2, base - j * tam * 0.9 - tam * 0.3, linea)
    c.setDash()
    c.setFont("Helvetica", 9)
    c.drawString(MARGEN, 1.7 * cm, "Recorta por la línea punteada.")
    _pie(c)
    c.save()


# ------------------------------------------------------------------
# Dibujos simples para colorear (solo contornos)
# ------------------------------------------------------------------
def _sol(c, x, y, r):
    c.circle(x, y, r)
    for i in range(12):
        import math
        a = i * math.pi / 6
        c.line(x + math.cos(a) * r * 1.2, y + math.sin(a) * r * 1.2,
               x + math.cos(a) * r * 1.6, y + math.sin(a) * r * 1.6)


def _arbol(c, x, y, s):
    c.setFillColorRGB(1, 1, 1)  # relleno blanco: tapa las líneas internas
    c.rect(x - 0.4 * s, y, 0.8 * s, 2.2 * s, fill=1)
    c.circle(x - 1.2 * s, y + 2.6 * s, 1.0 * s, fill=1)
    c.circle(x + 1.2 * s, y + 2.6 * s, 1.0 * s, fill=1)
    c.circle(x, y + 3.3 * s, 1.5 * s, fill=1)
    c.setFillColorRGB(0, 0, 0)


def _casa(c, x, y, s):
    c.rect(x, y, 4 * s, 3 * s)
    p = c.beginPath()
    p.moveTo(x - 0.4 * s, y + 3 * s)
    p.lineTo(x + 2 * s, y + 5 * s)
    p.lineTo(x + 4.4 * s, y + 3 * s)
    p.close()
    c.drawPath(p)
    c.rect(x + 1.5 * s, y, 1 * s, 1.8 * s)
    c.rect(x + 0.4 * s, y + 1.6 * s, 0.8 * s, 0.8 * s)
    c.rect(x + 2.8 * s, y + 1.6 * s, 0.8 * s, 0.8 * s)


def _flor(c, x, y, s):
    c.line(x, y, x, y + 3 * s)
    c.ellipse(x, y + 1 * s, x + 1.2 * s, y + 1.6 * s)
    for dx, dy in [(0, 0.7), (0, -0.7), (0.7, 0), (-0.7, 0)]:
        c.circle(x + dx * s, y + 3 * s + dy * s, 0.5 * s)
    c.circle(x, y + 3 * s, 0.35 * s)


def _pez(c, x, y, s):
    c.ellipse(x, y, x + 4 * s, y + 2 * s)
    p = c.beginPath()
    p.moveTo(x, y + 1 * s)
    p.lineTo(x - 1.3 * s, y + 1.8 * s)
    p.lineTo(x - 1.3 * s, y + 0.2 * s)
    p.close()
    c.drawPath(p)
    c.circle(x + 3.1 * s, y + 1.2 * s, 0.18 * s)


def _gota(c, x, y, s):
    p = c.beginPath()
    p.moveTo(x, y + 3 * s)
    p.curveTo(x + 1.8 * s, y + 1 * s, x + 1.6 * s, y - 0.6 * s, x, y - 0.6 * s)
    p.curveTo(x - 1.6 * s, y - 0.6 * s, x - 1.8 * s, y + 1 * s, x, y + 3 * s)
    c.drawPath(p)


def _naranja(c, x, y, s):
    c.circle(x, y, 0.7 * s)
    c.line(x, y + 0.7 * s, x + 0.1 * s, y + 1.0 * s)
    c.ellipse(x + 0.1 * s, y + 0.8 * s, x + 0.6 * s, y + 1.05 * s)


DIBUJOS = {"sol": _sol, "arbol": _arbol, "casa": _casa, "flor": _flor, "pez": _pez, "gota": _gota}


def colorear(ruta, titulo, indicacion, escena):
    """Lámina para colorear. 'escena' es una lista de (dibujo, x_cm, y_cm, escala)."""
    c = _nuevo(ruta)
    y = _encabezado(c, titulo, indicacion)
    c.setLineWidth(2.2)
    c.rect(MARGEN, 2.2 * cm, ANCHO - 2 * MARGEN, y - 2.4 * cm)
    for nombre, x_cm, y_cm, escala in escena:
        DIBUJOS[nombre](c, x_cm * cm, y_cm * cm, escala * cm)
    c.setLineWidth(1)
    _pie(c)
    c.save()


def contar(ruta, titulo, grupos):
    """Lámina para contar: grupos de naranjas con un recuadro para escribir el número."""
    c = _nuevo(ruta)
    y = _encabezado(c, titulo, "Cuenta las naranjas de cada fila, coloréalas y escribe el número.")
    c.setLineWidth(1.6)
    for i, cantidad in enumerate(grupos):
        yy = y - 0.8 * cm - i * 3.3 * cm
        for j in range(cantidad):
            _naranja(c, MARGEN + 1 * cm + j * 1.6 * cm, yy, 1 * cm)
        c.rect(ANCHO - MARGEN - 2.2 * cm, yy - 0.8 * cm, 2 * cm, 1.6 * cm)
    c.setLineWidth(1)
    _pie(c)
    c.save()


# ------------------------------------------------------------------
# PDF de la sesión de aprendizaje
# ------------------------------------------------------------------
def sesion(ruta, datos):
    """Sesión de aprendizaje de una página: propósito, momentos y materiales."""
    c = _nuevo(ruta)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(MARGEN, ALTO - 2 * cm, "SESIÓN DE APRENDIZAJE")
    c.setFont("Helvetica-Bold", 17)
    c.drawString(MARGEN, ALTO - 3 * cm, datos["titulo"])
    c.setFont("Helvetica", 11)
    c.drawString(MARGEN, ALTO - 3.8 * cm, f"Área: {datos['area']}    Grado: {datos['grado']}    Duración: 90 minutos")
    c.line(MARGEN, ALTO - 4.2 * cm, ANCHO - MARGEN, ALTO - 4.2 * cm)

    y = ALTO - 5.2 * cm
    bloques = [("Propósito", [datos["proposito"]])] + [
        (momento, pasos) for momento, pasos in datos["momentos"]
    ]
    for nombre, lineas in bloques:
        c.setFont("Helvetica-Bold", 13)
        c.drawString(MARGEN, y, nombre)
        y -= 0.7 * cm
        c.setFont("Helvetica", 11)
        for linea in lineas:
            for parte in _partir(f"• {linea}" if nombre != "Propósito" else linea, 88):
                c.drawString(MARGEN + 0.3 * cm, y, parte)
                y -= 0.55 * cm
        y -= 0.5 * cm
    _pie(c)
    c.save()


def _partir(texto, largo):
    palabras, lineas, actual = texto.split(), [], ""
    for palabra in palabras:
        if len(actual) + len(palabra) + 1 > largo:
            lineas.append(actual)
            actual = palabra
        else:
            actual = f"{actual} {palabra}".strip()
    if actual:
        lineas.append(actual)
    return lineas
