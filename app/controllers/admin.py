"""
app/controllers/admin.py
------------------------
Controlador del PANEL DE ADMINISTRACIÓN (solo rol 'admin').

CRUD completo:
  - Sesiones:   crear, listar, editar, eliminar
  - Materiales: crear, listar, editar, eliminar (dentro de cada sesión)
Además muestra las métricas de impacto (cuadernillos armados, páginas, etc.).
"""

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from app import db
from app.forms import MaterialForm, SesionForm
from app.models import TIPOS_MATERIAL, Descarga, Material, Sesion, Usuario
from app.utils import admin_requerido, eliminar_archivo, guardar_pdf

admin_bp = Blueprint("admin", __name__)


@admin_bp.before_request
@login_required
@admin_requerido
def proteger():
    """Se ejecuta antes de CADA ruta del panel: exige sesión iniciada y rol admin."""
    pass


# ------------------------------------------------------------------
# Panel y métricas
# ------------------------------------------------------------------
@admin_bp.route("/")
def panel():
    """Resumen general con métricas de impacto y listado de sesiones."""
    metricas = {
        "sesiones": Sesion.query.count(),
        "materiales": Material.query.count(),
        "docentes": Usuario.query.filter_by(rol="docente").count(),
        "cuadernillos": Descarga.query.count(),
        "paginas": db.session.query(func.coalesce(func.sum(Descarga.paginas_total), 0)).scalar(),
    }

    # Sesiones más usadas (top 5)
    mas_usadas = (
        db.session.query(Sesion, func.count(Descarga.id).label("total"))
        .join(Descarga, Descarga.sesion_id == Sesion.id)
        .group_by(Sesion.id)
        .order_by(func.count(Descarga.id).desc())
        .limit(5)
        .all()
    )

    # Materiales por tipo
    por_tipo = dict(
        db.session.query(Material.tipo, func.count(Material.id)).group_by(Material.tipo).all()
    )
    materiales_por_tipo = [(TIPOS_MATERIAL[t], por_tipo.get(t, 0)) for t in TIPOS_MATERIAL]

    sesiones = Sesion.query.order_by(Sesion.fecha_creacion.desc()).all()
    return render_template(
        "admin/panel.html",
        metricas=metricas,
        mas_usadas=mas_usadas,
        materiales_por_tipo=materiales_por_tipo,
        sesiones=sesiones,
    )


# ------------------------------------------------------------------
# CRUD de sesiones
# ------------------------------------------------------------------
@admin_bp.route("/sesion/nueva", methods=["GET", "POST"])
def sesion_nueva():
    """CREATE: registra una sesión nueva."""
    form = SesionForm()
    if form.validate_on_submit():
        sesion = Sesion(creado_por_id=current_user.id)
        if not _llenar_sesion(sesion, form):
            return render_template("admin/sesion_form.html", form=form, sesion=None)
        db.session.add(sesion)
        db.session.commit()
        flash("Sesión creada. Ahora agrega sus materiales de ayuda.", "success")
        return redirect(url_for("admin.materiales", sesion_id=sesion.id))
    if not form.is_submitted():
        form.autor.data = current_user.nombre
    return render_template("admin/sesion_form.html", form=form, sesion=None)


@admin_bp.route("/sesion/<int:sesion_id>/editar", methods=["GET", "POST"])
def sesion_editar(sesion_id):
    """UPDATE: modifica los datos de una sesión."""
    sesion = db.get_or_404(Sesion, sesion_id)
    form = SesionForm(obj=sesion)
    if form.validate_on_submit():
        if not _llenar_sesion(sesion, form):
            return render_template("admin/sesion_form.html", form=form, sesion=sesion)
        db.session.commit()
        flash("Sesión actualizada.", "success")
        return redirect(url_for("admin.panel"))
    return render_template("admin/sesion_form.html", form=form, sesion=sesion)


@admin_bp.route("/sesion/<int:sesion_id>/eliminar", methods=["POST"])
def sesion_eliminar(sesion_id):
    """DELETE: elimina la sesión, sus materiales y sus archivos."""
    sesion = db.get_or_404(Sesion, sesion_id)
    eliminar_archivo(sesion.archivo_pdf)
    for material in sesion.materiales:
        eliminar_archivo(material.archivo_pdf)
    Descarga.query.filter_by(sesion_id=sesion.id).update({"sesion_id": None})
    db.session.delete(sesion)
    db.session.commit()
    flash("Sesión eliminada.", "info")
    return redirect(url_for("admin.panel"))


def _llenar_sesion(sesion, form):
    """Copia los datos del formulario a la sesión. Devuelve False si el PDF es inválido."""
    sesion.titulo = form.titulo.data.strip()
    sesion.area = form.area.data
    sesion.grado = form.grado.data
    sesion.apto_multigrado = form.apto_multigrado.data
    sesion.proposito = form.proposito.data.strip()
    sesion.autor = form.autor.data.strip()
    sesion.licencia = form.licencia.data
    if form.archivo.data:
        try:
            nombre, paginas, peso = guardar_pdf(form.archivo.data)
        except ValueError as error:
            flash(str(error), "danger")
            return False
        eliminar_archivo(sesion.archivo_pdf)  # reemplaza el PDF anterior
        sesion.archivo_pdf, sesion.paginas, sesion.peso_kb = nombre, paginas, peso
    return True


# ------------------------------------------------------------------
# CRUD de materiales
# ------------------------------------------------------------------
@admin_bp.route("/sesion/<int:sesion_id>/materiales")
def materiales(sesion_id):
    """READ: lista los materiales de una sesión."""
    sesion = db.get_or_404(Sesion, sesion_id)
    return render_template("admin/materiales.html", sesion=sesion)


@admin_bp.route("/sesion/<int:sesion_id>/material/nuevo", methods=["GET", "POST"])
def material_nuevo(sesion_id):
    """CREATE: agrega un material a la sesión (el PDF es obligatorio)."""
    sesion = db.get_or_404(Sesion, sesion_id)
    form = MaterialForm()
    if form.validate_on_submit():
        if not form.archivo.data:
            flash("Debes subir el PDF del material.", "danger")
        else:
            material = Material(sesion_id=sesion.id)
            if _llenar_material(material, form):
                db.session.add(material)
                db.session.commit()
                flash("Material agregado.", "success")
                return redirect(url_for("admin.materiales", sesion_id=sesion.id))
    if not form.is_submitted():
        form.autor.data = current_user.nombre
    return render_template("admin/material_form.html", form=form, sesion=sesion, material=None)


@admin_bp.route("/material/<int:material_id>/editar", methods=["GET", "POST"])
def material_editar(material_id):
    """UPDATE: modifica un material (el PDF solo se cambia si se sube uno nuevo)."""
    material = db.get_or_404(Material, material_id)
    form = MaterialForm(obj=material)
    if form.validate_on_submit() and _llenar_material(material, form):
        db.session.commit()
        flash("Material actualizado.", "success")
        return redirect(url_for("admin.materiales", sesion_id=material.sesion_id))
    return render_template(
        "admin/material_form.html", form=form, sesion=material.sesion, material=material
    )


@admin_bp.route("/material/<int:material_id>/eliminar", methods=["POST"])
def material_eliminar(material_id):
    """DELETE: elimina un material y su archivo."""
    material = db.get_or_404(Material, material_id)
    sesion_id = material.sesion_id
    eliminar_archivo(material.archivo_pdf)
    db.session.delete(material)
    db.session.commit()
    flash("Material eliminado.", "info")
    return redirect(url_for("admin.materiales", sesion_id=sesion_id))


def _llenar_material(material, form):
    """Copia los datos del formulario al material. Devuelve False si el PDF es inválido."""
    material.titulo = form.titulo.data.strip()
    material.tipo = form.tipo.data
    material.descripcion = (form.descripcion.data or "").strip()
    material.blanco_negro = form.blanco_negro.data
    material.autor = form.autor.data.strip()
    material.licencia = form.licencia.data
    if form.archivo.data:
        try:
            nombre, paginas, peso = guardar_pdf(form.archivo.data)
        except ValueError as error:
            flash(str(error), "danger")
            return False
        eliminar_archivo(material.archivo_pdf)
        material.archivo_pdf, material.paginas, material.peso_kb = nombre, paginas, peso
    return True
