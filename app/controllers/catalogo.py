"""
app/controllers/catalogo.py
---------------------------
Controlador del CATÁLOGO (lo que usa el docente):
  - inicio:            catálogo de sesiones con filtros (público)
  - ver_sesion:        detalle de la sesión y sus materiales de ayuda (público)
  - armar_cuadernillo: une los materiales elegidos en un solo PDF (requiere login)
  - mis_cuadernillos:  historial del docente (requiere login)
  - guia:              cómo pasar el cuadernillo del celular a la laptop (público)
"""

import re

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.models import AREAS, GRADOS, Descarga, Material, Sesion
from app.services.cuadernillo import armar_cuadernillo

catalogo_bp = Blueprint("catalogo", __name__)


@catalogo_bp.route("/")
def inicio():
    """Catálogo de sesiones con búsqueda y filtros por área, grado y multigrado."""
    q = request.args.get("q", "").strip()
    area = request.args.get("area", "")
    grado = request.args.get("grado", "")
    multigrado = request.args.get("multigrado") == "1"

    consulta = Sesion.query
    if q:
        consulta = consulta.filter(Sesion.titulo.ilike(f"%{q}%"))  # el ORM evita inyección SQL
    if area in AREAS:
        consulta = consulta.filter_by(area=area)
    if grado in GRADOS:
        consulta = consulta.filter_by(grado=grado)
    if multigrado:
        consulta = consulta.filter_by(apto_multigrado=True)

    sesiones = consulta.order_by(Sesion.area, Sesion.grado, Sesion.titulo).all()
    return render_template(
        "catalogo/inicio.html",
        sesiones=sesiones,
        areas=AREAS,
        grados=GRADOS,
        filtros={"q": q, "area": area, "grado": grado, "multigrado": multigrado},
    )


@catalogo_bp.route("/sesion/<int:sesion_id>")
def ver_sesion(sesion_id):
    """Detalle de una sesión: el docente marca los materiales que quiere imprimir."""
    sesion = db.get_or_404(Sesion, sesion_id)
    return render_template("catalogo/sesion.html", sesion=sesion)


@catalogo_bp.route("/sesion/<int:sesion_id>/cuadernillo", methods=["POST"])
@login_required
def armar(sesion_id):
    """Arma el cuadernillo PDF con los materiales seleccionados y lo descarga."""
    sesion = db.get_or_404(Sesion, sesion_id)

    # Solo se aceptan materiales que realmente pertenecen a esta sesión
    ids = [int(i) for i in request.form.getlist("materiales") if i.isdigit()]
    materiales = Material.query.filter(
        Material.sesion_id == sesion.id, Material.id.in_(ids)
    ).order_by(Material.id).all()
    incluir_sesion = request.form.get("incluir_sesion") == "1"

    if not materiales and not (incluir_sesion and sesion.archivo_pdf):
        flash("Selecciona al menos un material para armar tu cuadernillo.", "warning")
        return redirect(url_for("catalogo.ver_sesion", sesion_id=sesion.id))

    pdf, paginas, peso_kb = armar_cuadernillo(sesion, materiales, incluir_sesion, current_user)

    # Registro para las métricas de impacto
    db.session.add(
        Descarga(
            usuario_id=current_user.id,
            sesion_id=sesion.id,
            cantidad_materiales=len(materiales),
            paginas_total=paginas,
            peso_kb=peso_kb,
        )
    )
    db.session.commit()

    nombre = re.sub(r"[^A-Za-z0-9]+", "_", sesion.titulo).strip("_")[:50]
    return send_file(
        pdf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"Cuadernillo_{nombre}.pdf",
    )


@catalogo_bp.route("/material/<int:material_id>/vista")
def vista_material(material_id):
    """Vista previa del PDF de un material (se abre en el navegador)."""
    material = db.get_or_404(Material, material_id)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], material.archivo_pdf)


@catalogo_bp.route("/sesion/<int:sesion_id>/vista")
def vista_sesion(sesion_id):
    """Vista previa del PDF de la sesión."""
    sesion = db.get_or_404(Sesion, sesion_id)
    if not sesion.archivo_pdf:
        abort(404)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], sesion.archivo_pdf)


@catalogo_bp.route("/mis-cuadernillos")
@login_required
def mis_cuadernillos():
    """Historial de cuadernillos armados por el docente."""
    descargas = (
        Descarga.query.filter_by(usuario_id=current_user.id)
        .order_by(Descarga.fecha.desc())
        .all()
    )
    return render_template("catalogo/mis_cuadernillos.html", descargas=descargas)


@catalogo_bp.route("/guia")
def guia():
    """Mini guía: pasar el cuadernillo del celular a la laptop sin internet."""
    return render_template("catalogo/guia.html")
