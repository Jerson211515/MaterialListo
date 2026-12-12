"""
app/__init__.py
---------------
Fábrica de la aplicación MaterialListo (patrón "Application Factory").

Aquí se crean y conectan las piezas principales:
  - db            → base de datos (Modelo en MVC)
  - login_manager → autenticación de usuarios
  - csrf          → protección de formularios contra ataques CSRF
"""

import os

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from config import Config

# Extensiones: se crean vacías y se conectan a la app dentro de create_app()
db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_class=Config):
    """Crea, configura y devuelve la aplicación Flask."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Crea las carpetas necesarias si todavía no existen
    os.makedirs(app.instance_path, exist_ok=True)          # base de datos
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)  # PDFs subidos

    # Conecta las extensiones con la aplicación
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    # Si alguien entra a una página protegida sin iniciar sesión,
    # se le envía al login con este mensaje
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Inicia sesión para acceder a esta página."
    login_manager.login_message_category = "warning"

    # ------------------------------------------------------------
    # RUTA TEMPORAL: solo para comprobar que la app enciende.
    # Se eliminará cuando creemos el controlador del catálogo.
    # ------------------------------------------------------------
    @app.route("/")
    def inicio_temporal():
        return "MaterialListo está funcionando ✔"

    return app