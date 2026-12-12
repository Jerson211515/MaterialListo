"""
app/models.py
-------------
MODELO (la "M" de MVC) de MaterialListo.

Define las tablas de la base de datos:
  - Usuario   → administradores y docentes
  - Sesion    → sesiones de aprendizaje
  - Material  → materiales de ayuda de cada sesión (el corazón de la app)
  - Descarga  → registro de cuadernillos armados (métricas de impacto)
"""

from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login_manager

# ------------------------------------------------------------------
# Listas de opciones (se usan en formularios y filtros)
# ------------------------------------------------------------------
AREAS = [
    "Comunicación",
    "Matemática",
    "Ciencia y Tecnología",
    "Personal Social",
    "Arte y Cultura",
    "Educación Física",
    "Educación Religiosa",
]

GRADOS = ["1.º grado", "2.º grado", "3.º grado", "4.º grado", "5.º grado", "6.º grado"]

TIPOS_MATERIAL = {
    "juego": "Juego",
    "colorear": "Para colorear",
    "completar": "Para completar",
    "sopa_letras": "Sopa de letras",
    "imagen": "Imagen / lámina",
    "otro": "Otro",
}

# Licencias: cada recurso declara cómo se puede usar (respeto a la propiedad intelectual)
LICENCIAS = [
    "CC BY 4.0",
    "CC BY-NC 4.0",
    "CC BY-SA 4.0",
    "Dominio público",
    "Autoría propia (todos los derechos reservados)",
]


# ------------------------------------------------------------------
# Tabla: Usuario
# ------------------------------------------------------------------
class Usuario(UserMixin, db.Model):
    """Persona que usa la app. Rol 'admin' gestiona contenido; rol 'docente' arma cuadernillos."""

    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False, index=True)
    # Nunca se guarda la contraseña real, solo su "hash" (huella cifrada)
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default="docente")
    institucion = db.Column(db.String(150))
    fecha_registro = db.Column(db.DateTime, default=datetime.now)

    descargas = db.relationship("Descarga", backref="usuario", lazy=True)

    def set_password(self, password):
        """Cifra la contraseña antes de guardarla."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Compara la contraseña ingresada con el hash guardado."""
        return check_password_hash(self.password_hash, password)

    @property
    def es_admin(self):
        return self.rol == "admin"

    def __repr__(self):
        return f"<Usuario {self.correo}>"


@login_manager.user_loader
def cargar_usuario(usuario_id):
    """Flask-Login usa esta función para recuperar al usuario de la sesión activa."""
    return db.session.get(Usuario, int(usuario_id))


# ------------------------------------------------------------------
# Tabla: Sesion (sesión de aprendizaje)
# ------------------------------------------------------------------
class Sesion(db.Model):
    """Sesión de aprendizaje: agrupa sus materiales de ayuda."""

    __tablename__ = "sesiones"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(150), nullable=False)
    area = db.Column(db.String(50), nullable=False)
    grado = db.Column(db.String(20), nullable=False)
    apto_multigrado = db.Column(db.Boolean, default=False)
    proposito = db.Column(db.Text, nullable=False)
    archivo_pdf = db.Column(db.String(255))      # PDF de la sesión (opcional)
    paginas = db.Column(db.Integer, default=0)
    peso_kb = db.Column(db.Integer, default=0)
    autor = db.Column(db.String(120), nullable=False)    # crédito al autor
    licencia = db.Column(db.String(60), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.now)
    creado_por_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    # Si se elimina una sesión, se eliminan también sus materiales
    materiales = db.relationship(
        "Material", backref="sesion", lazy=True, cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Sesion {self.titulo}>"


# ------------------------------------------------------------------
# Tabla: Material (material de ayuda de una sesión)
# ------------------------------------------------------------------
class Material(db.Model):
    """Material imprimible asociado a una sesión: juegos, fichas, láminas, etc."""

    __tablename__ = "materiales"

    id = db.Column(db.Integer, primary_key=True)
    sesion_id = db.Column(db.Integer, db.ForeignKey("sesiones.id"), nullable=False)
    titulo = db.Column(db.String(150), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)
    descripcion = db.Column(db.String(300))
    archivo_pdf = db.Column(db.String(255), nullable=False)
    paginas = db.Column(db.Integer, default=1)
    peso_kb = db.Column(db.Integer, default=0)
    # Indica si se puede imprimir en blanco y negro sin perder calidad (ahorro para el docente)
    blanco_negro = db.Column(db.Boolean, default=True)
    autor = db.Column(db.String(120), nullable=False)
    licencia = db.Column(db.String(60), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.now)

    @property
    def tipo_texto(self):
        """Devuelve el nombre legible del tipo (ej. 'sopa_letras' → 'Sopa de letras')."""
        return TIPOS_MATERIAL.get(self.tipo, "Otro")

    def __repr__(self):
        return f"<Material {self.titulo}>"


# ------------------------------------------------------------------
# Tabla: Descarga (registro de cuadernillos armados)
# ------------------------------------------------------------------
class Descarga(db.Model):
    """Cada vez que un docente arma un cuadernillo se registra aquí (métricas de impacto)."""

    __tablename__ = "descargas"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)
    sesion_id = db.Column(db.Integer, db.ForeignKey("sesiones.id"))
    cantidad_materiales = db.Column(db.Integer, default=0)
    paginas_total = db.Column(db.Integer, default=0)
    peso_kb = db.Column(db.Integer, default=0)
    fecha = db.Column(db.DateTime, default=datetime.now)

    sesion = db.relationship("Sesion")