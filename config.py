"""
config.py
---------
Configuración central de MaterialListo.

Los datos sensibles (como la clave secreta) NO se escriben aquí:
se leen desde el archivo .env, que no se sube a GitHub.
"""

import os
from dotenv import load_dotenv

# Ruta de la carpeta del proyecto (desde aquí se calculan las demás rutas)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Carga las variables del archivo .env
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Parámetros de configuración que usa toda la aplicación."""

    # --- Seguridad ---
    # Clave secreta: firma las cookies de sesión y los tokens CSRF.
    SECRET_KEY = os.environ.get("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError(
            "Falta SECRET_KEY. Crea el archivo .env con tu clave secreta."
        )

    # Las cookies de sesión no se pueden leer desde JavaScript (evita robos por XSS)
    SESSION_COOKIE_HTTPONLY = True
    # Las cookies no se envían en peticiones desde otros sitios (refuerza CSRF)
    SESSION_COOKIE_SAMESITE = "Lax"
    # Mensajes de validación de formularios en español (traducciones de WTForms)
    WTF_I18N_ENABLED = False

    # --- Base de datos ---
    # SQLite: un solo archivo, no requiere instalar un servidor de base de datos
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(
        BASE_DIR, "instance", "materiallisto.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Archivos subidos ---
    # Carpeta donde se guardan los PDF de sesiones y materiales
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")
    # Solo se aceptan PDF (evita que suban archivos peligrosos)
    ALLOWED_EXTENSIONS = {"pdf"}
    # Tamaño máximo por archivo: 10 MB (protege el servidor y la conexión del docente)
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024