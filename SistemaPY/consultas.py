# ============================================
# consultas.py — Consultas de lectura a MySQL
# ============================================

from datetime import date, datetime
from db import get_db


def _convertir_floats(filas, campos):
    """Convierte columnas Decimal de MySQL a float para las plantillas."""
    for fila in filas:
        for campo in campos:
            if fila.get(campo) is not None:
                fila[campo] = float(fila[campo])
    return filas


def obtener_catalogos():
    """Carga usuarios, métodos de pago, proveedores, categorías y productos activos."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id_usuario, nombre FROM USUARIO WHERE activo = TRUE")
    usuarios = cursor.fetchall()

    cursor.execute("SELECT id_metodo, nombre FROM METODO_PAGO")
    metodos = cursor.fetchall()

    cursor.execute("SELECT id_proveedor, nombre_empresa FROM PROVEEDOR WHERE activo = TRUE")
    proveedores = cursor.fetchall()

    cursor.execute("SELECT id_categoria, nombre FROM CATEGORIA ORDER BY nombre ASC")
    categorias = cursor.fetchall()

    cursor.execute("""
        SELECT p.id_producto, p.nombre, p.precio_venta, p.costo_promedio,
               p.stock_actual, p.id_categoria, c.nombre AS categoria
        FROM PRODUCTO p
        JOIN CATEGORIA c ON c.id_categoria = p.id_categoria
        WHERE p.activo = TRUE
        ORDER BY c.nombre, p.nombre
    """)
    prods = _convertir_floats(cursor.fetchall(), ['precio_venta', 'costo_promedio'])

    cursor.execute("""
        SELECT DISTINCT c.id_proveedor, dc.id_producto
        FROM COMPRA c
        JOIN DETALLE_COMPRA dc ON dc.id_compra = c.id_compra
    """)
    prov_prods = {}
    for f in cursor.fetchall():
        prov_prods.setdefault(f['id_proveedor'], []).append(f['id_producto'])

    cursor.close()
    return {
        'usuarios':      usuarios,
        'metodos_pago':  metodos,
        'proveedores':   proveedores,
        'categorias':    categorias,
        'prods_activos': prods,
        'prov_prods':    prov_prods,
        'now':           datetime.now(),
    }


def obtener_resumen():
    """Devuelve las métricas principales del día y saldos pendientes."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    hoy = date.today().isoformat()

    cursor.execute("""
        SELECT IFNULL(SUM(d.subtotal), 0) AS ventas_hoy,
               IFNULL(SUM(d.subtotal - d.cantidad * d.costo_unitario), 0) AS ganancia_hoy,
               COUNT(DISTINCT v.id_venta) AS num_ventas
        FROM VENTA v
        JOIN DETALLE_VENTA d ON d.id_venta = v.id_venta
        WHERE DATE(v.fecha_hora) = %s AND v.anulada = FALSE
    """, (hoy,))
    ventas = cursor.fetchone()

    cursor.execute("SELECT COUNT(*) AS total FROM vw_stock_bajo")
    stock_bajo = cursor.fetchone()['total']

    cursor.execute("""
        SELECT IFNULL(SUM(saldo), 0) AS deuda_total,
               COUNT(*) AS compras_pendientes
        FROM vw_saldo_compra
        WHERE estado_pago != 'Pagado'
    """)
    deudas = cursor.fetchone()
    cursor.close()

    return {
        'ventas_hoy':         float(ventas['ventas_hoy']),
        'ganancia_hoy':       float(ventas['ganancia_hoy']),
        'num_ventas':         ventas['num_ventas'],
        'stock_bajo':         stock_bajo,
        'deuda_total':        float(deudas['deuda_total']),
        'compras_pendientes': deudas['compras_pendientes'],
    }


def obtener_productos():
    """Lista completa de productos (activos primero)."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.id_producto, p.nombre, c.nombre AS categoria,
               p.codigo_barras, p.precio_venta, p.costo_promedio,
               p.stock_actual, p.stock_minimo, p.activo
        FROM PRODUCTO p
        JOIN CATEGORIA c ON c.id_categoria = p.id_categoria
        ORDER BY p.activo DESC, c.nombre, p.nombre
    """)
    datos = _convertir_floats(cursor.fetchall(), ['precio_venta', 'costo_promedio'])
    cursor.close()
    return datos


def obtener_ventas():
    """Historial de ventas con productos y pagos."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT v.id_venta, v.fecha_hora, u.nombre AS atendiente,
               v.anulada,
               IFNULL(SUM(d.subtotal), 0) AS total,
               GROUP_CONCAT(CONCAT(d.cantidad, 'x ', pr.nombre) SEPARATOR ', ') AS detalle,
               (SELECT GROUP_CONCAT(CONCAT(mp.nombre, ': ', pv.monto, ' Bs') SEPARATOR ' | ')
                FROM PAGO_VENTA pv
                JOIN METODO_PAGO mp ON mp.id_metodo = pv.id_metodo
                WHERE pv.id_venta = v.id_venta) AS pagos
        FROM VENTA v
        JOIN USUARIO u ON u.id_usuario = v.id_usuario
        LEFT JOIN DETALLE_VENTA d ON d.id_venta = v.id_venta
        LEFT JOIN PRODUCTO pr ON pr.id_producto = d.id_producto
        GROUP BY v.id_venta, v.fecha_hora, u.nombre, v.anulada
        ORDER BY v.fecha_hora DESC
    """)
    datos = _convertir_floats(cursor.fetchall(), ['total'])
    cursor.close()
    return datos


def obtener_compras():
    """Historial de compras y deudas pendientes por proveedor."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT sc.id_compra, sc.nombre_empresa, sc.fecha_compra,
               sc.total_compra, sc.total_pagado, sc.saldo, sc.estado_pago,
               (SELECT GROUP_CONCAT(CONCAT(dc.cantidad_empaques, ' caj x ', pr.nombre) SEPARATOR ', ')
                FROM DETALLE_COMPRA dc
                JOIN PRODUCTO pr ON pr.id_producto = dc.id_producto
                WHERE dc.id_compra = sc.id_compra) AS detalle
        FROM vw_saldo_compra sc
        ORDER BY sc.fecha_compra DESC
    """)
    datos = _convertir_floats(cursor.fetchall(), ['total_compra', 'total_pagado', 'saldo'])
    cursor.close()
    return datos


def obtener_stock_bajo():
    """Productos en o por debajo de su stock mínimo."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vw_stock_bajo ORDER BY (stock_actual - stock_minimo) ASC")
    datos = cursor.fetchall()
    cursor.close()
    return datos


def obtener_cierres():
    """Historial de cierres de caja."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT cc.*, u.nombre AS cajero
        FROM CIERRE_CAJA cc
        JOIN USUARIO u ON u.id_usuario = cc.id_usuario
        ORDER BY cc.fecha_cierre DESC
    """)
    datos = _convertir_floats(
        cursor.fetchall(),
        ['efectivo_esperado', 'efectivo_contado', 'total_qr', 'diferencia'],
    )
    cursor.close()
    return datos


def obtener_ganancias():
    """Ganancias diarias (últimos 30 días con movimiento)."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vw_ganancia_diaria ORDER BY dia DESC LIMIT 30")
    datos = _convertir_floats(cursor.fetchall(), ['ventas', 'costo', 'ganancia'])
    cursor.close()
    return datos
