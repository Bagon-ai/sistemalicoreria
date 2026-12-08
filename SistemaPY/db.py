# ============================================
# db.py — Conexión centralizada a MySQL
# ============================================

from flask import g
import mysql.connector

DB_CONFIG = {
    'host':     '127.0.0.1',
    'database': 'licoreria',
    'user':     'root',
    'password': '65009689x',
    'charset':  'utf8mb4',
}


def get_db():
    """Reutiliza una única conexión a MySQL por petición HTTP."""
    if 'db' not in g:
        g.db = mysql.connector.connect(**DB_CONFIG)
    return g.db


def close_db(error=None):
    """Cierra automáticamente la conexión al terminar la petición."""
    db = g.pop('db', None)
    if db is not None and db.is_connected():
        db.close()
