"""
app/controllers/auth.py
-----------------------
Controlador de AUTENTICACIÓN: registro, inicio y cierre de sesión.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app import db
from app.forms import LoginForm, RegistroForm
from app.models import Usuario
from app.utils import es_url_segura

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():
    """Crea una cuenta nueva. Por seguridad, el rol siempre es 'docente'."""
    if current_user.is_authenticated:
        return redirect(url_for("catalogo.inicio"))

    form = RegistroForm()
    if form.validate_on_submit():
        usuario = Usuario(
            nombre=form.nombre.data.strip(),
            correo=form.correo.data.strip().lower(),
            institucion=(form.institucion.data or "").strip(),
            rol="docente",  # nadie puede registrarse como administrador
        )
        usuario.set_password(form.password.data)
        db.session.add(usuario)
        db.session.commit()

        login_user(usuario)
        flash(f"¡Bienvenido(a), {usuario.nombre}! Tu cuenta fue creada.", "success")
        return redirect(url_for("catalogo.inicio"))

    return render_template("auth/registro.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Inicio de sesión con correo y contraseña."""
    if current_user.is_authenticated:
        return redirect(url_for("catalogo.inicio"))

    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(correo=form.correo.data.strip().lower()).first()

        # Mensaje genérico: no revela si el correo existe o no (buena práctica de seguridad)
        if usuario is None or not usuario.check_password(form.password.data):
            flash("Correo o contraseña incorrectos.", "danger")
            return render_template("auth/login.html", form=form)

        login_user(usuario, remember=form.recordar.data)
        flash(f"Hola, {usuario.nombre}.", "success")

        # Vuelve a la página que pidió, solo si pertenece a este sitio
        destino = request.args.get("next")
        if destino and es_url_segura(destino):
            return redirect(destino)
        if usuario.es_admin:
            return redirect(url_for("admin.panel"))
        return redirect(url_for("catalogo.inicio"))

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """Cierra la sesión. Se usa POST (con token CSRF) para evitar cierres forzados."""
    logout_user()
    flash("Cerraste sesión correctamente.", "info")
    return redirect(url_for("catalogo.inicio"))
