# ============================================
# routes/catalogo.py — Productos, Categorías y Proveedores
# ============================================

from flask import Blueprint, request, redirect, flash
import mysql.connector
from db import get_db

catalogo_bp = Blueprint('catalogo', __name__)


@catalogo_bp.route('/productos/nuevo', methods=['POST'])
def nuevo_producto():
    """Registra un nuevo producto en el catálogo."""
    try:
        nombre        = request.form['nombre'].strip()
        id_categoria  = int(request.form['id_categoria'])
        precio_venta  = float(request.form['precio_venta'])
        costo_inicial = float(request.form.get('costo_inicial') or 0.0)
        stock_actual  = int(request.form.get('stock_actual') or 0)
        stock_minimo  = int(request.form.get('stock_minimo') or 5)
        codigo_barras = request.form.get('codigo_barras', '').strip() or None

        if precio_venta <= 0:
            flash("El precio de venta debe ser mayor a 0 Bs.", "danger")
            return redirect('/productos')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO PRODUCTO
                (id_categoria, nombre, codigo_barras, precio_venta, costo_promedio, stock_actual, stock_minimo, activo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)
        """, (id_categoria, nombre, codigo_barras, precio_venta, costo_inicial, stock_actual, stock_minimo))
        conn.commit()
        cursor.close()

        flash(f"🎉 ¡Producto '{nombre}' agregado correctamente al catálogo!", "success")
    except mysql.connector.Error as err:
        if err.errno == 1062:
            flash(f"Ya existe un producto con el nombre o código '{nombre}'.", "danger")
        else:
            flash(f"Error al guardar producto: {err}", "danger")

    return redirect('/productos')


@catalogo_bp.route('/productos/editar/<int:id_producto>', methods=['POST'])
def editar_producto(id_producto):
    """Edita nombre, categoría, precio de venta y stock mínimo."""
    try:
        nombre       = request.form['nombre'].strip()
        id_categoria = int(request.form['id_categoria'])
        precio_venta = float(request.form['precio_venta'])
        stock_minimo = int(request.form.get('stock_minimo') or 0)

        if precio_venta <= 0:
            flash("El precio debe ser mayor a 0.", "danger")
            return redirect('/productos')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE PRODUCTO
            SET nombre = %s, id_categoria = %s, precio_venta = %s, stock_minimo = %s
            WHERE id_producto = %s
        """, (nombre, id_categoria, precio_venta, stock_minimo, id_producto))
        conn.commit()
        cursor.close()

        flash(f"✏️ Producto '{nombre}' actualizado correctamente.", "success")
    except mysql.connector.Error as err:
        if err.errno == 1062:
            flash("Ya existe otro producto con ese nombre.", "danger")
        else:
            flash(f"Error al editar: {err}", "danger")

    return redirect('/productos')


@catalogo_bp.route('/productos/toggle/<int:id_producto>', methods=['POST'])
def toggle_producto(id_producto):
    """Activa o desactiva un producto sin borrar su historial."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE PRODUCTO SET activo = NOT activo WHERE id_producto = %s", (id_producto,))
        conn.commit()
        cursor.close()
        flash("Estado del producto actualizado.", "info")
    except Exception as err:
        flash(f"Error: {err}", "danger")
    return redirect('/productos')


@catalogo_bp.route('/productos/eliminar/<int:id_producto>', methods=['POST'])
def eliminar_producto(id_producto):
    """Elimina un producto si no tiene historial; de lo contrario, lo desactiva."""
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT (SELECT COUNT(*) FROM DETALLE_VENTA WHERE id_producto = %s) AS ventas,
                   (SELECT COUNT(*) FROM DETALLE_COMPRA WHERE id_producto = %s) AS compras
        """, (id_producto, id_producto))
        hist = cursor.fetchone()

        if hist['ventas'] > 0 or hist['compras'] > 0:
            cursor.execute("UPDATE PRODUCTO SET activo = FALSE WHERE id_producto = %s", (id_producto,))
            flash("⚠️ El producto tiene historial de ventas/compras. Se DESACTIVÓ para preservar la contabilidad.", "warning")
        else:
            cursor.execute("DELETE FROM PRODUCTO WHERE id_producto = %s", (id_producto,))
            flash("🗑️ Producto eliminado completamente.", "info")

        conn.commit()
        cursor.close()
    except Exception as err:
        flash(f"Error al eliminar: {err}", "danger")
    return redirect('/productos')


@catalogo_bp.route('/categorias/nueva', methods=['POST'])
def nueva_categoria():
    """Crea una nueva categoría de productos."""
    try:
        nombre = request.form['nombre'].strip()
        if not nombre:
            flash("El nombre de la categoría no puede estar vacío.", "danger")
            return redirect('/productos')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO CATEGORIA (nombre) VALUES (%s)", (nombre,))
        conn.commit()
        cursor.close()

        flash(f"📁 ¡Categoría '{nombre}' creada con éxito!", "success")
    except mysql.connector.Error as err:
        if err.errno == 1062:
            flash(f"La categoría '{nombre}' ya existe.", "warning")
        else:
            flash(f"Error al crear categoría: {err}", "danger")
    return redirect('/productos')


@catalogo_bp.route('/proveedores/nuevo', methods=['POST'])
def nuevo_proveedor():
    """Registra un nuevo proveedor o agencia."""
    try:
        nombre_empresa = request.form['nombre_empresa'].strip()
        telefono       = request.form.get('telefono', '').strip() or None
        dia_visita     = request.form.get('dia_visita') or None
        es_agencia     = 1 if request.form.get('es_agencia') == 'on' else 0

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO PROVEEDOR (nombre_empresa, telefono, dia_visita, es_agencia, activo)
            VALUES (%s, %s, %s, %s, TRUE)
        """, (nombre_empresa, telefono, dia_visita, es_agencia))
        conn.commit()
        cursor.close()

        flash(f"🚚 ¡Proveedor '{nombre_empresa}' registrado con éxito!", "success")
    except mysql.connector.Error as err:
        if err.errno == 1062:
            flash(f"El proveedor '{nombre_empresa}' ya está registrado.", "warning")
        else:
            flash(f"Error al guardar proveedor: {err}", "danger")
    return redirect('/compras')


@catalogo_bp.route('/proveedores/toggle/<int:id_proveedor>', methods=['POST'])
def toggle_proveedor(id_proveedor):
    """Activa o desactiva un proveedor sin perder historial de deudas."""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE PROVEEDOR SET activo = NOT activo WHERE id_proveedor = %s", (id_proveedor,))
        conn.commit()
        cursor.close()
        flash("Estado del proveedor actualizado.", "info")
    except Exception as err:
        flash(f"Error: {err}", "danger")
    return redirect('/compras')
