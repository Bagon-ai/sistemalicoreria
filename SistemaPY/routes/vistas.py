# ============================================
# routes/vistas.py — Rutas de visualización (GET)
# ============================================

from flask import Blueprint, render_template
from consultas import (
    obtener_resumen,
    obtener_productos,
    obtener_ventas,
    obtener_compras,
    obtener_stock_bajo,
    obtener_cierres,
    obtener_ganancias,
)

vistas_bp = Blueprint('vistas', __name__)


@vistas_bp.route('/')
@vistas_bp.route('/resumen')
def resumen():
    return render_template(
        'resumen.html',
        pagina='resumen',
        resumen=obtener_resumen(),
        stock_bajo=obtener_stock_bajo(),
        ventas_recientes=obtener_ventas()[:10],
    )


@vistas_bp.route('/productos')
def productos():
    return render_template('productos.html', pagina='productos', productos=obtener_productos())


@vistas_bp.route('/ventas')
def ventas():
    return render_template('ventas.html', pagina='ventas', ventas=obtener_ventas())


@vistas_bp.route('/compras')
def compras():
    return render_template('compras.html', pagina='compras', compras=obtener_compras())


@vistas_bp.route('/stock')
def stock():
    return render_template('stock.html', pagina='stock', stock_bajo=obtener_stock_bajo())


@vistas_bp.route('/cierres')
def cierres():
    return render_template('cierres.html', pagina='cierres', cierres=obtener_cierres())


@vistas_bp.route('/ganancias')
def ganancias():
    datos = obtener_ganancias()
    return render_template(
        'ganancias.html',
        pagina='ganancias',
        ganancias=datos,
        total_ventas=sum(d['ventas'] for d in datos),
        total_costo=sum(d['costo'] for d in datos),
        total_ganancia=sum(d['ganancia'] for d in datos),
    )
