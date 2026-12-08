# ============================================
# app.py — Punto de entrada de la aplicación
# ============================================

from flask import Flask
from db import close_db
from consultas import obtener_catalogos
from routes.vistas import vistas_bp
from routes.catalogo import catalogo_bp
from routes.operaciones import operaciones_bp

app = Flask(__name__)
app.secret_key = 'licoreria-secreta-2026-rapida'

# Cierre automático de conexión MySQL al terminar cada petición
app.teardown_appcontext(close_db)


# Inyección global de catálogos a las plantillas HTML
@app.context_processor
def inject_catalogs():
    return obtener_catalogos()


# Registro modular de rutas (Blueprints)
app.register_blueprint(vistas_bp)
app.register_blueprint(catalogo_bp)
app.register_blueprint(operaciones_bp)


if __name__ == '__main__':
    print("=" * 50)
    print("  Licorería — Panel Optimizado y Modular")
    print("  Abre en tu navegador: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
