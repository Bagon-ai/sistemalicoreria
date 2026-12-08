# ============================================
# routes/operaciones.py — Ventas, Compras y Abonos (ACID)
# ============================================

from flask import Blueprint, request, redirect, flash
from db import get_db

operaciones_bp = Blueprint('operaciones', __name__)


def _calcular_venta(form, precio_venta):
    """Calcula cantidad total, precio unitario, monto total y descripción."""
    es_paquete = form.get('es_paquete') == 'on'
    unidades_x_paquete = int(form.get('unidades_x_paquete') or 1)

    if es_paquete and unidades_x_paquete > 1:
        cantidad_paquetes = int(form.get('cantidad_paquetes') or 1)
        precio_paquete = form.get('precio_paquete', '').strip()
        cantidad_total = cantidad_paquetes * unidades_x_paquete

        if precio_paquete:
            precio_unitario = float(precio_paquete) / unidades_x_paquete
            total_pago = float(precio_paquete) * cantidad_paquetes
        else:
            precio_unitario = float(precio_venta)
            total_pago = precio_unitario * cantidad_total

        descripcion = f"{cantidad_paquetes} paquete(s) de {unidades_x_paquete} unid."
    else:
        cantidad_total = int(form.get('cantidad') or 1)
        precio_unitario = float(precio_venta)
        total_pago = precio_unitario * cantidad_total
        descripcion = f"{cantidad_total} unidad(es)"

    return cantidad_total, precio_unitario, total_pago, descripcion


@operaciones_bp.route('/ventas/nueva', methods=['POST'])
def nueva_venta():
    """Registra una venta individual o por paquete dentro de una transacción."""
    conn = None
    cursor = None
    try:
        id_usuario  = int(request.form['id_usuario'])
        id_producto = int(request.form['id_producto'])
        id_metodo   = int(request.form['id_metodo'])

        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT nombre, precio_venta, costo_promedio, stock_actual FROM PRODUCTO WHERE id_producto = %s",
            (id_producto,),
        )
        prod = cursor.fetchone()

        if not prod:
            flash("Producto no encontrado.", "danger")
            return redirect('/ventas')

        cantidad_total, precio_unitario, total_pago, descripcion = _calcular_venta(
            request.form, prod['precio_venta']
        )
        if cantidad_total <= 0:
            flash("La cantidad vendida debe ser mayor a 0.", "danger")
            return redirect('/ventas')

        if prod['stock_actual'] < cantidad_total:
            flash(f"❌ Stock insuficiente para '{prod['nombre']}'. Solo quedan {prod['stock_actual']} unidades.", "danger")
            return redirect('/ventas')

        cursor.execute("INSERT INTO VENTA (id_usuario, fecha_hora) VALUES (%s, NOW())", (id_usuario,))
        id_venta = cursor.lastrowid

        cursor.execute("""
            INSERT INTO DETALLE_VENTA (id_venta, id_producto, cantidad, precio_unitario, costo_unitario)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_venta, id_producto, cantidad_total, precio_unitario, float(prod['costo_promedio'])))

        cursor.execute(
            "INSERT INTO PAGO_VENTA (id_venta, id_metodo, monto) VALUES (%s, %s, %s)",
            (id_venta, id_metodo, total_pago),
        )

        conn.commit()
        flash(
            f"✅ Venta #{id_venta}: {descripcion} de '{prod['nombre']}' por {total_pago:.2f} Bs. "
            f"Stock restante: {prod['stock_actual'] - cantidad_total}.",
            "success",
        )
    except Exception as err:
        if conn is not None:
            conn.rollback()
        flash(f"Error en venta: {err}", "danger")
    finally:
        if cursor is not None:
            cursor.close()

    return redirect('/ventas')


@operaciones_bp.route('/ventas/anular/<int:id_venta>', methods=['POST'])
def anular_venta(id_venta):
    """Anula una venta; el trigger de MySQL devuelve el stock automáticamente."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE VENTA SET anulada = TRUE WHERE id_venta = %s AND anulada = FALSE", (id_venta,))
        conn.commit()
        cursor.close()
        flash(f"⚠️ Venta #{id_venta} ANULADA. El stock fue devuelto.", "warning")
    except Exception as err:
        flash(f"Error al anular: {err}", "danger")
    return redirect('/ventas')


@operaciones_bp.route('/compras/nueva', methods=['POST'])
def nueva_compra():
    """Registra compra al proveedor y abono inicial dentro de una transacción."""
    conn = None
    cursor = None
    try:
        id_proveedor         = int(request.form['id_proveedor'])
        id_usuario           = int(request.form['id_usuario'])
        id_producto          = int(request.form['id_producto'])
        cantidad_empaques    = int(request.form['cantidad_empaques'])
        unidades_por_empaque = int(request.form['unidades_por_empaque'])
        costo_por_empaque    = float(request.form['costo_por_empaque'])
        id_metodo            = int(request.form['id_metodo'])
        monto_pagado         = float(request.form.get('monto_pagado') or 0)

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO COMPRA (id_proveedor, id_usuario, fecha_compra) VALUES (%s, %s, NOW())",
            (id_proveedor, id_usuario),
        )
        id_compra = cursor.lastrowid

        cursor.execute("""
            INSERT INTO DETALLE_COMPRA (id_compra, id_producto, cantidad_empaques, unidades_por_empaque, costo_por_empaque)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_compra, id_producto, cantidad_empaques, unidades_por_empaque, costo_por_empaque))

        if monto_pagado > 0:
            cursor.execute("""
                INSERT INTO PAGO_COMPRA (id_compra, id_metodo, fecha_pago, monto)
                VALUES (%s, %s, NOW(), %s)
            """, (id_compra, id_metodo, monto_pagado))

        conn.commit()
        flash(f"📦 Compra #{id_compra} guardada (+{cantidad_empaques * unidades_por_empaque} unidades ingresadas).", "success")
    except Exception as err:
        if conn is not None:
            conn.rollback()
        flash(f"Error en compra: {err}", "danger")
    finally:
        if cursor is not None:
            cursor.close()

    return redirect('/compras')


@operaciones_bp.route('/compras/abonar', methods=['POST'])
def abonar_compra():
    """Registra un abono posterior a una compra con deuda pendiente."""
    try:
        id_compra = int(request.form['id_compra'])
        id_metodo = int(request.form['id_metodo'])
        monto     = float(request.form['monto'])

        if monto <= 0:
            flash("El monto del abono debe ser mayor a 0.", "danger")
            return redirect('/compras')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO PAGO_COMPRA (id_compra, id_metodo, fecha_pago, monto) VALUES (%s, %s, NOW(), %s)",
            (id_compra, id_metodo, monto),
        )
        conn.commit()
        cursor.close()
        flash(f"💳 Abono de {monto:.2f} Bs registrado a la Compra #{id_compra}.", "success")
    except Exception as err:
        flash(f"Error al abonar: {err}", "danger")
    return redirect('/compras')
