"""
app/forms.py
------------
Formularios de MaterialListo (Flask-WTF).

Cada formulario:
  - valida los datos en el servidor (no se confía solo en el navegador),
  - incluye automáticamente un token CSRF (protección contra envíos falsificados).
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    EqualTo,
    Length,
    Optional,
    Regexp,
    ValidationError,
)

from app.models import AREAS, GRADOS, LICENCIAS, TIPOS_MATERIAL, Usuario

# Patrón simple para validar correos (nombre@dominio.ext)
PATRON_CORREO = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class FormularioBase(FlaskForm):
    """Base de todos los formularios: mensajes de validación en español."""

    class Meta:
        locales = ["es"]


# ------------------------------------------------------------------
# Autenticación
# ------------------------------------------------------------------
class LoginForm(FormularioBase):
    """Inicio de sesión."""

    correo = StringField(
        "Correo electrónico",
        validators=[DataRequired(), Regexp(PATRON_CORREO, message="Correo no válido.")],
    )
    password = PasswordField("Contraseña", validators=[DataRequired()])
    recordar = BooleanField("Mantener la sesión iniciada")
    enviar = SubmitField("Ingresar")


class RegistroForm(FormularioBase):
    """Registro público: siempre crea usuarios con rol 'docente'."""

    nombre = StringField("Nombre completo", validators=[DataRequired(), Length(3, 100)])
    correo = StringField(
        "Correo electrónico",
        validators=[DataRequired(), Regexp(PATRON_CORREO, message="Correo no válido.")],
    )
    institucion = StringField(
        "Institución educativa (opcional)", validators=[Optional(), Length(max=150)]
    )
    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(),
            Length(min=8, message="La contraseña debe tener al menos 8 caracteres."),
        ],
    )
    confirmar = PasswordField(
        "Repite la contraseña",
        validators=[DataRequired(), EqualTo("password", message="Las contraseñas no coinciden.")],
    )
    enviar = SubmitField("Crear mi cuenta")

    def validate_correo(self, campo):
        """Evita registrar dos cuentas con el mismo correo."""
        if Usuario.query.filter_by(correo=campo.data.strip().lower()).first():
            raise ValidationError("Ya existe una cuenta con este correo.")


# ------------------------------------------------------------------
# Gestión de contenido (solo administradores)
# ------------------------------------------------------------------
class SesionForm(FormularioBase):
    """Crear o editar una sesión de aprendizaje."""

    titulo = StringField("Título de la sesión", validators=[DataRequired(), Length(3, 150)])
    area = SelectField("Área", choices=[(a, a) for a in AREAS])
    grado = SelectField("Grado", choices=[(g, g) for g in GRADOS])
    apto_multigrado = BooleanField("Apta para aulas multigrado")
    proposito = TextAreaField(
        "Propósito de aprendizaje", validators=[DataRequired(), Length(10, 1000)]
    )
    autor = StringField("Autor(a)", validators=[DataRequired(), Length(3, 120)])
    licencia = SelectField("Licencia", choices=[(l, l) for l in LICENCIAS])
    archivo = FileField(
        "PDF de la sesión (opcional)",
        validators=[FileAllowed(["pdf"], "Solo se permiten archivos PDF.")],
    )
    enviar = SubmitField("Guardar sesión")


class MaterialForm(FormularioBase):
    """Crear o editar un material de ayuda."""

    titulo = StringField("Título del material", validators=[DataRequired(), Length(3, 150)])
    tipo = SelectField("Tipo", choices=list(TIPOS_MATERIAL.items()))
    descripcion = TextAreaField("Descripción breve", validators=[Optional(), Length(max=300)])
    blanco_negro = BooleanField("Se puede imprimir en blanco y negro", default=True)
    autor = StringField("Autor(a)", validators=[DataRequired(), Length(3, 120)])
    licencia = SelectField("Licencia", choices=[(l, l) for l in LICENCIAS])
    archivo = FileField(
        "Archivo PDF",
        validators=[FileAllowed(["pdf"], "Solo se permiten archivos PDF.")],
    )
    enviar = SubmitField("Guardar material")
