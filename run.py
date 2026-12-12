"""
run.py
------
Punto de entrada de MaterialListo.

Uso:
    python run.py
Luego abrir en el navegador: http://127.0.0.1:5000
"""

from app import create_app

# Crea la aplicación usando la fábrica definida en app/__init__.py
app = create_app()

if __name__ == "__main__":
    # debug=True muestra los errores en detalle y recarga la app al guardar cambios.
    # IMPORTANTE: solo para desarrollo. En producción debe ir en False,
    # porque el modo debug expone información interna del sistema.
    app.run(debug=True)