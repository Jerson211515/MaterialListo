"""
app/__init__.py
---------------
Fábrica de la aplicación MaterialListo (patrón "Application Factory").

Aquí se crean y conectan las piezas principales:
  - db            → base de datos (Modelo en MVC)
  - login_manager → autenticación de usuarios
  - csrf          → protección de formularios contra ataques CSRF
  - blueprints    → controladores (auth, catálogo y administración)
"""

import os
from datetime import datetime

from flask import Flask, render_template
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

    # Crea las tablas de la base de datos si todavía no existen
    with app.app_context():
        from app import models  # noqa: F401  (registra los modelos)
        db.create_all()

    # Registra los controladores (Blueprints)
    from app.controllers.admin import admin_bp
    from app.controllers.auth import auth_bp
    from app.controllers.catalogo import catalogo_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(catalogo_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    _registrar_seguridad(app)
    _registrar_errores(app)

    @app.context_processor
    def datos_globales():
        """Variables disponibles en todas las plantillas."""
        return {"anio_actual": datetime.now().year}

    return app


def _registrar_seguridad(app):
    """Cabeceras HTTP de seguridad que se agregan a cada respuesta."""

    @app.after_request
    def cabeceras(respuesta):
        # Evita que el navegador "adivine" el tipo de archivo
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        # Evita que otros sitios muestren MaterialListo dentro de un iframe (clickjacking)
        respuesta.headers["X-Frame-Options"] = "SAMEORIGIN"
        respuesta.headers["Referrer-Policy"] = "same-origin"
        # Política de contenido: solo se cargan estilos, scripts y fuentes de este mismo sitio
        respuesta.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; frame-ancestors 'self'"
        )
        return respuesta


def _registrar_errores(app):
    """Páginas amigables para los errores más comunes."""
    mensajes = {
        403: ("Acceso restringido", "Esta sección es solo para administradores."),
        404: ("Página no encontrada", "Lo que buscas no existe o fue eliminado."),
        413: ("Archivo muy pesado", "El PDF supera el límite de 10 MB."),
    }

    def manejador(error):
        codigo = getattr(error, "code", 500)
        titulo, detalle = mensajes.get(codigo, ("Algo salió mal", "Intenta nuevamente."))
        return render_template("error.html", codigo=codigo, titulo=titulo, detalle=detalle), codigo

    for codigo in mensajes:
        app.register_error_handler(codigo, manejador)
