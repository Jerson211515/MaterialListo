# MaterialListo

Aplicación web para que docentes de escuelas rurales con poca conectividad elijan el **material de ayuda** de sus sesiones de aprendizaje (juegos, fichas para completar, láminas para colorear, sopas de letras) y lo descarguen en **un solo PDF listo para imprimir**, que se abre sin internet y se pasa del celular a la laptop por cable USB o Bluetooth.

Proyecto académico del curso **Programación Web** (Universidad Continental) · Autor: **Jerson Chris Cossio Cortez**.

## Funcionalidades

| Rol | Puede |
|---|---|
| Visitante (sin cuenta) | Ver el catálogo, filtrar por área, grado y multigrado, ver la vista previa de cada material y leer la guía para pasar el PDF a la laptop |
| Docente | Todo lo anterior, más armar y descargar cuadernillos PDF y ver su historial |
| Administrador | CRUD completo de sesiones y materiales, y panel de métricas de impacto |

## Tecnologías

- **Python 3.12+** y **Flask 3** (framework, arquitectura MVC)
- **Flask-SQLAlchemy** + **SQLite** (Modelo / base de datos)
- **Flask-Login** (autenticación) y **Flask-WTF** (formularios con protección CSRF)
- **pypdf** (une los PDF del cuadernillo) y **reportlab** (genera la portada y los materiales de demostración)
- **Bootstrap 5.3** y **Bootstrap Icons** (diseño responsive), guardados localmente en `app/static/vendor`

## Instalación

```bash
python -m venv venv
venv\Scripts\activate          # En Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # En Linux/Mac: cp .env.example .env
```

Abre `.env` y coloca una clave secreta. Para generarla:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Carga los datos de prueba (5 sesiones y 18 materiales) y enciende la app:

```bash
python seed.py
python run.py
```

Luego abre http://127.0.0.1:5000

### Usuarios de prueba

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | admin@materiallisto.pe | Admin2026! |
| Docente | docente@materiallisto.pe | Docente2026! |

## Estructura (MVC)

```
MaterialListo/
├── app/
│   ├── __init__.py          # Fábrica de la app, seguridad y manejo de errores
│   ├── models.py            # MODELO: Usuario, Sesion, Material, Descarga
│   ├── forms.py             # Formularios validados (Flask-WTF)
│   ├── utils.py             # Autorización por rol y carga segura de PDF
│   ├── controllers/         # CONTROLADORES (Blueprints)
│   │   ├── auth.py          #   registro, login, logout
│   │   ├── catalogo.py      #   catálogo, cuadernillo, guía
│   │   └── admin.py         #   CRUD de sesiones y materiales, métricas
│   ├── services/
│   │   └── cuadernillo.py   # Une portada + sesión + materiales en un PDF
│   ├── templates/           # VISTAS (Jinja2)
│   └── static/              # CSS, JS y librerías locales
├── config.py                # Configuración (lee .env)
├── run.py                   # Punto de entrada
├── seed.py                  # Datos de prueba
└── generador_materiales.py  # Crea los PDF de demostración (autoría propia)
```

## Seguridad aplicada

- Contraseñas guardadas como *hash* (Werkzeug), nunca en texto plano.
- Protección **CSRF** en todos los formularios, incluido el cierre de sesión.
- Autorización por roles: el panel `/admin` exige rol administrador (error 403 si no).
- Consultas mediante el ORM (SQLAlchemy), que evita la inyección SQL.
- Plantillas Jinja2 con *autoescape*, que evita XSS.
- Archivos: solo PDF, máximo 10 MB, verificación de la firma `%PDF` y nombre seguro.
- Cabeceras HTTP: `Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options`.
- Clave secreta fuera del código (`.env`, excluido de Git).
- Redirecciones solo hacia el mismo sitio y mensajes de login genéricos.

## Licencias

- **Código de MaterialListo:** licencia MIT (ver `LICENSE`).
- **Materiales de demostración:** autoría propia de Jerson Chris Cossio Cortez, licencia CC BY 4.0.

### Software de terceros

| Componente | Licencia |
|---|---|
| Flask, Werkzeug, Jinja2, itsdangerous, click, MarkupSafe | BSD-3-Clause |
| Flask-SQLAlchemy, Flask-WTF, WTForms | BSD-3-Clause |
| Flask-Login, blinker | MIT |
| SQLAlchemy | MIT |
| pypdf | BSD-3-Clause |
| reportlab | BSD |
| python-dotenv | BSD-3-Clause |
| Pillow | MIT-CMU |
| Bootstrap 5.3.3 · Bootstrap Icons 1.11.3 | MIT |
