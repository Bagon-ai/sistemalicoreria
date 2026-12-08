/* ============================================
   static/js/app.js — Interactividad del Panel
   ============================================ */

var provProductos = {};
var mainEl = document.querySelector('main.main');
if (mainEl && mainEl.dataset.provProds) {
    try {
        provProductos = JSON.parse(mainEl.dataset.provProds);
    } catch (err) {
        provProductos = {};
    }
}

// ==========================================
// HELPERS REUTILIZABLES DE FILTRO (VENTA / COMPRA)
// ==========================================
function _seleccionarPrimeraVisible(selectElem, primeraOpcion, alCambiar) {
    if (primeraOpcion) {
        primeraOpcion.selected = true;
        if (alCambiar) alCambiar(selectElem);
    }
}

function filtrarSelectTexto(selectId, texto, alCambiar) {
    var selectElem = document.getElementById(selectId);
    if (!selectElem) return;

    var term = texto.toLowerCase();
    var primera = null;
    for (var i = 0; i < selectElem.options.length; i++) {
        var opt = selectElem.options[i];
        var match = opt.text.toLowerCase().includes(term);
        opt.style.display = match ? '' : 'none';
        if (match && !primera) primera = opt;
    }
    _seleccionarPrimeraVisible(selectElem, primera, alCambiar);
}

function filtrarSelectCategoria(selectId, btnClass, idCat, btn, buscadorId, alCambiar) {
    document.querySelectorAll('.' + btnClass).forEach(function (b) {
        b.className = 'badge badge-neutral filter-btn ' + btnClass;
    });
    btn.className = 'badge badge-info filter-btn ' + btnClass;

    var selectElem = document.getElementById(selectId);
    if (!selectElem) return;

    var primera = null;
    for (var i = 0; i < selectElem.options.length; i++) {
        var opt = selectElem.options[i];
        var cat = opt.getAttribute('data-cat');
        var match = (idCat === 'todas' || String(cat) === String(idCat));
        opt.style.display = match ? '' : 'none';
        if (match && !primera) primera = opt;
    }
    _seleccionarPrimeraVisible(selectElem, primera, alCambiar);

    var buscador = document.getElementById(buscadorId);
    if (buscador) buscador.value = '';
}

// ==========================================
// VENTAS
// ==========================================
var precioActual = 0;

function actualizarInfoProducto(selectElem) {
    var opt = selectElem && selectElem.options ? selectElem.options[selectElem.selectedIndex] : null;
    if (opt) {
        precioActual = parseFloat(opt.getAttribute('data-precio') || 0);
        recalcularTotalVenta();
    }
}

function recalcularTotalVenta() {
    var preview = document.getElementById('total_cobro_preview');
    if (!preview) return;

    var esPaquete = document.getElementById('toggle_paquete');
    var total = 0;

    if (esPaquete && esPaquete.checked) {
        var cantPacks  = parseInt(document.getElementById('cantidad_paquetes').value || 1, 10);
        var uniPack    = parseInt(document.getElementById('unidades_x_paquete').value || 6, 10);
        var precioPack = document.getElementById('precio_paquete').value;

        total = (precioPack && parseFloat(precioPack) > 0)
            ? parseFloat(precioPack) * cantPacks
            : precioActual * cantPacks * uniPack;
    } else {
        var cant = parseInt(document.getElementById('cantidad').value || 1, 10);
        total = precioActual * cant;
    }

    preview.innerText = total.toFixed(2) + ' Bs';
}

function toggleModoPaquete() {
    var esPaq = document.getElementById('toggle_paquete').checked;
    document.getElementById('modo-individual').style.display = esPaq ? 'none' : '';
    document.getElementById('modo-paquete').style.display = esPaq ? '' : 'none';
    recalcularTotalVenta();
}

function filtrarTextoVenta(texto) {
    filtrarSelectTexto('id_producto', texto, actualizarInfoProducto);
}

function filtrarCategoriaVenta(idCat, btn) {
    filtrarSelectCategoria('id_producto', 'cat-btn-v', idCat, btn, 'buscar_producto', actualizarInfoProducto);
}

// ==========================================
// COMPRAS
// ==========================================
function filtrarTextoCompra(texto) {
    filtrarSelectTexto('id_producto_c', texto, null);
}

function filtrarCategoriaCompra(idCat, btn) {
    filtrarSelectCategoria('id_producto_c', 'cat-btn-c', idCat, btn, 'buscar_producto_c', null);
}

function filtrarPorProveedor(idProv) {
    if (!idProv) return;
    var selectElem = document.getElementById('id_producto_c');
    if (!selectElem) return;

    var prodsDelProv = provProductos[idProv] || [];
    var primera = null;

    for (var i = 0; i < selectElem.options.length; i++) {
        var opt = selectElem.options[i];
        var coincide = (prodsDelProv.length === 0) || prodsDelProv.indexOf(parseInt(opt.value, 10)) !== -1;
        opt.style.display = coincide ? '' : 'none';
        if (coincide && !primera) primera = opt;
    }
    _seleccionarPrimeraVisible(selectElem, primera, null);

    document.querySelectorAll('.cat-btn-c').forEach(function (b) {
        b.className = 'badge badge-neutral filter-btn cat-btn-c';
    });
    var buscador = document.getElementById('buscar_producto_c');
    if (buscador) buscador.value = '';
}

// ==========================================
// UTILIDADES GENERALES
// ==========================================
function toggleEdit(idProd) {
    var row = document.getElementById('edit-row-' + idProd);
    if (row) row.style.display = (row.style.display === 'none') ? '' : 'none';
}

function toggleBox(id) {
    var box = document.getElementById(id);
    if (box) box.style.display = (box.style.display === 'none' || box.style.display === '') ? 'block' : 'none';
}

document.querySelectorAll('.stock-bar[data-pct]').forEach(function (el) {
    el.style.width = el.getAttribute('data-pct') + '%';
});
