"""
app/services/cuadernillo.py
---------------------------
Servicio que ARMA EL CUADERNILLO: une en un solo PDF
  1. una portada con el índice y los créditos/licencias,
  2. el PDF de la sesión (opcional),
  3. los materiales que eligió el docente.

Un solo archivo = una sola descarga, se abre sin internet
y se pasa fácilmente del celular a la laptop.
"""

import io
import os
from datetime import datetime

from flask import current_app
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas


def _portada(sesion, materiales, incluir_sesion, docente):
    """Genera la portada (en blanco y negro) y la devuelve como PDF en memoria."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    ancho, alto = A4
    x = 2 * cm
    y = alto - 2.5 * cm

    # Encabezado
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y, "MaterialListo · Cuadernillo de trabajo")
    c.setLineWidth(1.5)
    c.line(x, y - 0.3 * cm, ancho - x, y - 0.3 * cm)

    # Título de la sesión
    y -= 2 * cm
    c.setFont("Helvetica-Bold", 20)
    for linea in _partir(sesion.titulo, 40):
        c.drawString(x, y, linea)
        y -= 0.9 * cm

    c.setFont("Helvetica", 12)
    y -= 0.2 * cm
    multigrado = " · Apta para multigrado" if sesion.apto_multigrado else ""
    c.drawString(x, y, f"{sesion.area} · {sesion.grado}{multigrado}")
    y -= 0.7 * cm
    c.drawString(x, y, f"Docente: {docente.nombre}")
    y -= 0.7 * cm
    c.drawString(x, y, f"Armado el: {datetime.now().strftime('%d/%m/%Y')}")

    # Índice
    y -= 1.5 * cm
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, "Contenido")
    y -= 0.8 * cm
    c.setFont("Helvetica", 11)
    numero = 1
    if incluir_sesion and sesion.archivo_pdf:
        c.drawString(x, y, f"{numero}. Sesión de aprendizaje ({sesion.paginas} pág.)")
        y -= 0.6 * cm
        numero += 1
    for m in materiales:
        texto = f"{numero}. {m.titulo} — {m.tipo_texto} ({m.paginas} pág.)"
        for linea in _partir(texto, 85):
            c.drawString(x, y, linea)
            y -= 0.6 * cm
        numero += 1

    # Créditos y licencias (respeto a la propiedad intelectual)
    y -= 0.8 * cm
    c.setFont("Helvetica-Bold", 13)
    c.drawString(x, y, "Créditos y licencias")
    y -= 0.8 * cm
    c.setFont("Helvetica", 10)
    creditos = []
    if incluir_sesion and sesion.archivo_pdf:
        creditos.append(f"Sesión: {sesion.autor} — {sesion.licencia}")
    creditos += [f"{m.titulo}: {m.autor} — {m.licencia}" for m in materiales]
    for credito in creditos:
        for linea in _partir(credito, 95):
            if y < 3 * cm:  # si no entra, nueva página
                c.showPage()
                y = alto - 2.5 * cm
                c.setFont("Helvetica", 10)
            c.drawString(x, y, linea)
            y -= 0.5 * cm

    # Pie de página
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(
        x,
        1.5 * cm,
        "Respeta la licencia de cada recurso. Generado con MaterialListo.",
    )
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer


def _partir(texto, largo):
    """Divide un texto en líneas de máximo 'largo' caracteres (sin cortar palabras)."""
    palabras, lineas, actual = texto.split(), [], ""
    for palabra in palabras:
        if len(actual) + len(palabra) + 1 > largo:
            lineas.append(actual)
            actual = palabra
        else:
            actual = f"{actual} {palabra}".strip()
    if actual:
        lineas.append(actual)
    return lineas or [""]


def armar_cuadernillo(sesion, materiales, incluir_sesion, docente):
    """
    Une portada + sesión + materiales en un único PDF.

    Devuelve: (pdf_en_memoria, total_de_paginas, peso_en_kb)
    """
    carpeta = current_app.config["UPLOAD_FOLDER"]
    escritor = PdfWriter()

    escritor.append(PdfReader(_portada(sesion, materiales, incluir_sesion, docente)))

    if incluir_sesion and sesion.archivo_pdf:
        escritor.append(PdfReader(os.path.join(carpeta, sesion.archivo_pdf)))

    for material in materiales:
        escritor.append(PdfReader(os.path.join(carpeta, material.archivo_pdf)))

    salida = io.BytesIO()
    escritor.write(salida)
    total_paginas = len(escritor.pages)
    peso_kb = max(1, round(salida.tell() / 1024))
    salida.seek(0)
    return salida, total_paginas, peso_kb
