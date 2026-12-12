"""
app/utils.py
------------
Funciones de apoyo reutilizables:
  - admin_requerido: restringe rutas a administradores (autorización)
  - es_url_segura:   evita redirecciones a sitios externos (open redirect)
  - guardar_pdf:     valida y guarda un PDF subido de forma segura
  - eliminar_archivo: borra un PDF del disco
"""

import os
import uuid
from functools import wraps
from urllib.parse import urljoin, urlparse

from flask import abort, current_app, request
from flask_login import current_user
from pypdf import PdfReader
from werkzeug.utils import secure_filename


def admin_requerido(vista):
    """Decorador: solo deja pasar a usuarios con rol 'admin'. Si no, error 403."""

    @wraps(vista)
    def envoltura(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.es_admin:
            abort(403)
        return vista(*args, **kwargs)

    return envoltura


def es_url_segura(destino):
    """True si la URL de destino pertenece a este mismo sitio."""
    base = urlparse(request.host_url)
    prueba = urlparse(urljoin(request.host_url, destino))
    return prueba.scheme in ("http", "https") and base.netloc == prueba.netloc


def guardar_pdf(archivo):
    """
    Valida y guarda un PDF subido.

    Seguridad aplicada:
      1. Nombre limpio (secure_filename) + prefijo aleatorio (evita sobrescribir archivos).
      2. Se revisa la "firma" del archivo (%PDF) y no solo la extensión.
      3. Se intenta abrir con pypdf: si está dañado o no es PDF, se rechaza.

    Devuelve: (nombre_guardado, numero_de_paginas, peso_en_kb)
    Lanza ValueError si el archivo no es un PDF válido.
    """
    if archivo.stream.read(4) != b"%PDF":
        raise ValueError("El archivo no es un PDF válido.")
    archivo.stream.seek(0)

    nombre = f"{uuid.uuid4().hex[:10]}_{secure_filename(archivo.filename)}"
    ruta = os.path.join(current_app.config["UPLOAD_FOLDER"], nombre)
    archivo.save(ruta)

    try:
        paginas = len(PdfReader(ruta).pages)
    except Exception:
        os.remove(ruta)
        raise ValueError("No se pudo leer el PDF. Revisa que no esté dañado.")

    peso_kb = max(1, round(os.path.getsize(ruta) / 1024))
    return nombre, paginas, peso_kb


def eliminar_archivo(nombre):
    """Borra un archivo de la carpeta de subidas (si existe)."""
    if not nombre:
        return
    ruta = os.path.join(current_app.config["UPLOAD_FOLDER"], nombre)
    if os.path.exists(ruta):
        os.remove(ruta)
