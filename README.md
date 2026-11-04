# Análisis de Requerimientos y Diseño Conceptual - Base de Datos Licorería

Este documento contiene el levantamiento de información, la especificación de entidades, diccionario de datos, relaciones justificadas y reglas de integridad para el sistema de inventario, ventas y gestión de caja de una licorería familiar.

---

## 1. Narración del Cliente, Actores, Eventos y Restricciones

### Descripción del Negocio
La dueña opera un negocio familiar enfocado en la venta de bebidas alcohólicas (cervezas, licores finos/caros), gaseosas, golosinas y helados. Su modelo combina la venta minorista directa en mostrador con el abastecimiento al por mayor a través de agencias distribuidoras o compras independientes.

"Hola, miren, tengo mi licorería y la verdad es tardado llevar la cuenta de todo a mano. Trabajo con mi familia y a veces no sé exactamente qué tenemos o qué falta comprar hasta que la repisa queda vacía. Todos los días vendo de todo un poco: soda, helados y chocolates, hasta licores caros. La gente me paga en efectivo y mucho por QR. Al final del día (o a la semana), nos sentamos con mi familia a sumar en cuadernos todo lo que vendimos y el dinero que hay en caja para ver cuánto ganamos o si nos falta plata. Además, los proveedores de las agencias de cerveza y licores vienen ciertos días, y nos cuesta saber rápido cuánto les debemos o cuánto producto necesitamos pedirles. Quiero algo sencillo para registrar las ventas rápido (que no me atrase la atención al cliente) y que al final del día saber cuánto vendí en efectivo, cuánto por QR, qué cosas se están terminando y si ganamos plata o no."

### Actores
- **Atendientes (Familiares / Dueña / Hijo):** Registran las ventas diarias en mostrador, realizan los cierres de caja y gestionan el stock. Modelados en la entidad `USUARIO`.
- **Clientes:** Compran productos al detalle y pagan mediante Efectivo o Transferencia QR (`METODO_PAGO`).
- **Proveedores / Agencias:** Visitan el local en días específicos para entregar mercadería por cajas o paquetes al por mayor, generando cuentas pagadas o deudas a crédito (`PROVEEDOR` y `PAGO_COMPRA`).

### Eventos del Negocio
1. **Venta Rápida en Mostrador:** Salida de productos al detalle (unidades) que requiere un registro inmediato para no demorar la atención.
2. **Cobro Multimétodo:** Recepción del dinero dividiendo el ingreso exacto entre Efectivo y QR (`PAGO_VENTA`).
3. **Recepción de Mercadería al Por Mayor:** Ingreso de productos por empaque (cajas, fardos), los cuales se traducen a unidades individuales para el inventario de venta y actualización del costo promedio ponderado (`DETALLE_COMPRA`).
4. **Arqueo y Cierre de Caja:** Consolidación diaria/semanal para verificar el total en efectivo, el total recaudado en QR y contrastar contra lo vendido (`CIERRE_CAJA`).
5. **Evaluación de Pérdidas y Ganancias:** Cálculo de ganancia neta restando el costo histórico de los productos vendidos mediante vistas analíticas (`vw_ganancia_diaria`).
6. **Control de Stock y Pedidos:** Verificación visual o por sistema de productos por agotarse para hacer pedidos en el día de visita del proveedor (`vw_stock_bajo`).
7. **Gestión de Deudas a Proveedores:** Seguimiento de facturas pendientes de pago a crédito mediante abonos parciales o totales (`vw_saldo_compra`).

### Restricciones Operativas
- **Velocidad en Caja:** El proceso de registro de ventas no puede requerir más de 2 o 3 pasos para evitar filas.
- **Desglose de Pago:** Una sola venta puede ser pagada combinando efectivo y QR.
- **Control de Stock por Unidades:** Aunque el producto se compre por cajas de 12 o 24 unidades, el inventario debe restar unidades sueltas de forma automática mediante disparadores (`TRIGGERS`).

---

## 2. Entidades y Atributos

- **CATEGORIA:** Clasificación para agrupar los artículos (ej. Licores, Cervezas, Sodas, Golosinas, Helados).
  * *Atributos:* Identificador único, nombre de la categoría.
- **USUARIO:** Registra a los miembros de la familia o atendientes que operan el sistema y realizan las ventas o compras.
  * *Atributos:* Identificador único, nombre del usuario, estado de actividad.
- **METODO_PAGO:** Catálogo normalizado de las formas de cobro aceptadas (Efectivo, QR, etc.).
  * *Atributos:* Identificador único, nombre del método de pago.
- **PROVEEDOR:** Empresas, agencias de licor/cerveza o distribuidores independientes que surten el negocio.
  * *Atributos:* Identificador único, nombre de la empresa/agencia, teléfono de contacto, día fijado de visita, indicador de agencia oficial, estado activo.
- **PRODUCTO:** Representa cada ítem individual que se comercializa en la licorería.
  * *Atributos:* Identificador único, categoría asociada, nombre comercial, código de barras opcional, precio de venta al detalle, costo promedio ponderado, inventario actual en unidades, inventario mínimo de alerta, estado activo.
- **VENTA:** Evento que registra la transacción comercial completa en el mostrador.
  * *Atributos:* Identificador único, usuario atendiente, fecha y hora exacta de la transacción, indicador de anulación lógica.
- **DETALLE_VENTA:** Desglose línea por línea de los productos incluidos en una venta específica.
  * *Atributos:* Identificador único, venta asociada, producto vendido, cantidad de unidades vendidas, precio unitario histórico congelado, costo unitario histórico congelado, subtotal (columna generada).
- **PAGO_VENTA:** Registro contable de cómo se cobra una venta (Efectivo y/o QR).
  * *Atributos:* Identificador único, venta asociada, método de pago, monto abonado con dicho método.
- **COMPRA:** Transacción de abastecimiento realizada con un proveedor (ingreso de mercadería).
  * *Atributos:* Identificador único, proveedor asociado, usuario responsable, fecha de recepción.
- **DETALLE_COMPRA:** Desglose de los empaques al por mayor recibidos en una compra específica.
  * *Atributos:* Identificador único, compra asociada, producto abastecido, cantidad de empaques comprados, unidades que contiene cada empaque, costo pagado por empaque, subtotal (columna generada).
- **PAGO_COMPRA:** Registro de abonos o pagos parciales/totales realizados a las compras de proveedores para control de deudas.
  * *Atributos:* Identificador único, compra asociada, método de pago, fecha de pago, monto abonado.
- **CIERRE_CAJA:** Registro histórico del arqueo de caja diario para control de efectivo y transferencias QR.
  * *Atributos:* Identificador único, usuario responsable, fecha y hora del cierre, efectivo esperado por sistema, efectivo contado físicamente, total recaudado en QR, diferencia (columna generada), observaciones.

---

## 3. Claves Primarias y Tipos Básicos para los Atributos

| Entidad | Atributo | Tipo de Dato | Rol | Descripción |
| :--- | :--- | :--- | :--- | :--- |
| **CATEGORIA** | `id_categoria` | `INT` | **PK** | Clave primaria autonumérica. |
| | `nombre` | `VARCHAR(50)` | Atributo | Nombre de la categoría (ej. Cervezas). |
| **USUARIO** | `id_usuario` | `INT` | **PK** | Clave primaria autonumérica. |
| | `nombre` | `VARCHAR(50)` | Atributo | Nombre del atendiente / dueña. |
| | `activo` | `BOOLEAN` | Atributo | Estado del usuario en el sistema. |
| **METODO_PAGO** | `id_metodo` | `TINYINT` | **PK** | Clave primaria autonumérica. |
| | `nombre` | `VARCHAR(20)` | Atributo | Nombre del método (`'Efectivo'`, `'QR'`). |
| **PROVEEDOR** | `id_proveedor` | `INT` | **PK** | Clave primaria autonumérica. |
| | `nombre_empresa` | `VARCHAR(100)`| Atributo | Razón social o nombre comercial. |
| | `telefono` | `VARCHAR(20)` | Atributo | Teléfono del preventista o agencia. |
| | `dia_visita` | `ENUM(...)` | Atributo | Día de la semana de visita pautada. |
| | `es_agencia` | `BOOLEAN` | Atributo | `TRUE` si es agencia oficial. |
| **PRODUCTO** | `id_producto` | `INT` | **PK** | Clave primaria autonumérica. |
| | `id_categoria` | `INT` | **FK** | Relación con categoría. |
| | `nombre` | `VARCHAR(100)`| Atributo | Nombre o descripción del producto. |
| | `codigo_barras` | `VARCHAR(30)` | Atributo | Código opcional para agilizar caja. |
| | `precio_venta` | `DECIMAL(10,2)`| Atributo | Precio de venta por unidad al cliente. |
| | `costo_promedio` | `DECIMAL(10,2)`| Atributo | Costo ponderado para cálculo de ganancia. |
| | `stock_actual` | `INT` | Atributo | Cantidad de unidades físicas en estante. |
| | `stock_minimo` | `INT` | Atributo | Umbral de alerta para reposición. |
| **VENTA** | `id_venta` | `INT` | **PK** | Clave primaria autonumérica. |
| | `id_usuario` | `INT` | **FK** | Atendiente que registró la venta. |
| | `fecha_hora` | `DATETIME` | Atributo | Estampa de tiempo exacta del cobro. |
| | `anulada` | `BOOLEAN` | Atributo | Control lógico de anulación (`TRUE`/`FALSE`). |
| **DETALLE_VENTA**| `id_detalle_venta`| `INT` | **PK** | Clave primaria autonumérica. |
| | `id_venta` | `INT` | **FK** | Venta asociada. |
| | `id_producto` | `INT` | **FK** | Producto vendido. |
| | `cantidad` | `INT` | Atributo | Unidades vendidas. |
| | `precio_unitario` | `DECIMAL(10,2)`| Atributo | Precio congelado al instante de la venta. |
| | `costo_unitario` | `DECIMAL(10,2)`| Atributo | Costo congelado para cálculo de ganancia histórica. |
| | `subtotal` | `DECIMAL(10,2)`| **Generado** | `cantidad` * `precio_unitario` (`STORED`). |
| **PAGO_VENTA** | `id_pago` | `INT` | **PK** | Clave primaria autonumérica. |
| | `id_venta` | `INT` | **FK** | Venta asociada. |
| | `id_metodo` | `TINYINT` | **FK** | Método de pago utilizado. |
| | `monto` | `DECIMAL(10,2)`| Atributo | Cantidad de dinero recibida por este método. |
| **COMPRA** | `id_compra` | `INT` | **PK** | Clave primaria autonumérica. |
| | `id_proveedor` | `INT` | **FK** | Proveedor que abastece. |
| | `id_usuario` | `INT` | **FK** | Usuario que registra la compra. |
| | `fecha_compra` | `DATETIME` | Atributo | Fecha de recepción de la mercadería. |
| **DETALLE_COMPRA**| `id_detalle_compra`| `INT` | **PK** | Clave primaria autonumérica. |
| | `id_compra` | `INT` | **FK** | Compra asociada. |
| | `id_producto` | `INT` | **FK** | Producto abastecido. |
| | `cantidad_empaques`| `INT` | Atributo | Número de cajas/packs adquiridos. |
| | `unidades_por_empaque`| `INT` | Atributo | Unidades dentro de cada caja (ej. 12, 24). |
| | `costo_por_empaque`| `DECIMAL(10,2)`| Atributo | Precio pagado por la caja completa. |
| | `subtotal` | `DECIMAL(10,2)`| **Generado** | `cantidad_empaques` * `costo_por_empaque` (`STORED`). |
| **PAGO_COMPRA** | `id_pago_compra`| `INT` | **PK** | Clave primaria autonumérica. |
| | `id_compra` | `INT` | **FK** | Compra a la que se abona. |
| | `id_metodo` | `TINYINT` | **FK** | Método de pago del abono. |
| | `fecha_pago` | `DATETIME` | Atributo | Estampa de tiempo del pago. |
| | `monto` | `DECIMAL(10,2)`| Atributo | Importe abonado a la deuda. |
| **CIERRE_CAJA** | `id_cierre` | `INT` | **PK** | Clave primaria autonumérica. |
| | `id_usuario` | `INT` | **FK** | Usuario que realiza el arqueo. |
| | `fecha_cierre` | `DATETIME` | Atributo | Fecha y hora del cierre de caja. |
| | `efectivo_esperado`| `DECIMAL(10,2)`| Atributo | Monto en efectivo calculado por sistema. |
| | `efectivo_contado`| `DECIMAL(10,2)`| Atributo | Dinero físico contado en gaveta. |
| | `total_qr` | `DECIMAL(10,2)`| Atributo | Total recaudado mediante transferencias QR. |
| | `diferencia` | `DECIMAL(10,2)`| **Generado** | `efectivo_contado - efectivo_esperado` (`STORED`). |
| | `observacion` | `VARCHAR(200)`| Atributo | Notas sobre faltantes o sobrantes. |

---

## 4. Relaciones entre Entidades y Cardinalidades

- **CATEGORIA (1) a PRODUCTO (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Una categoría contiene de 1 a N productos; un producto pertenece estrictamente a 1 categoría).
  * *Justificación:* Permite clasificar el inventario de forma estructurada (3FN).
- **USUARIO (1) a VENTA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un usuario registra de 0 a N ventas; una venta es atendida por 1 solo usuario).
  * *Justificación:* Permite auditar qué miembro de la familia procesó cada transacción en el mostrador.
- **USUARIO (1) a COMPRA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un usuario registra de 0 a N compras; una compra es recepcionada por 1 solo usuario).
- **METODO_PAGO (1) a PAGO_VENTA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un método de pago se usa en 0 a N pagos de venta; un pago de venta utiliza 1 solo método).
  * *Justificación:* Normaliza los métodos de pago evitando redundancia de texto y facilitando la escalabilidad a nuevos medios digitales.
- **METODO_PAGO (1) a PAGO_COMPRA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un método se utiliza para 0 a N abonos a proveedores; un abono usa 1 método).
- **VENTA (1) a DETALLE_VENTA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Una venta posee de 1 a N renglones de detalle; un renglón pertenece a 1 sola venta).
  * *Justificación:* Una venta multielemento requiere filas separadas en el detalle para cada producto.
- **PRODUCTO (1) a DETALLE_VENTA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un producto se registra en 0 a N detalles de venta; un detalle apunta a 1 producto).
  * *Justificación:* Resuelve la relación muchos a muchos entre Venta y Producto, congelando el precio e historial unitario al momento de la venta.
- **VENTA (1) a PAGO_VENTA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Una venta recibe de 1 a N registros de pago; un pago pertenece a 1 sola venta).
  * *Justificación:* Permite pagos mixtos (ej. parte en efectivo y parte por QR).
- **PROVEEDOR (1) a COMPRA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un proveedor abastece de 0 a N compras; una compra se realiza a 1 solo proveedor).
- **COMPRA (1) a DETALLE_COMPRA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Una compra incluye de 1 a N detalles de mercadería; un detalle pertenece a 1 sola compra).
- **PRODUCTO (1) a DETALLE_COMPRA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Un producto es abastecido en 0 a N detalles de compra; un detalle abastece a 1 producto).
- **COMPRA (1) a PAGO_COMPRA (N) — [1:N]**
  * *Cardinalidad:* `1:N` (Una compra posee de 0 a N abonos registrados; un abono pertenece a 1 sola compra).
  * *Justificación:* Permite compras a crédito con pagos parciales (vistas de saldos pendientes).
- **CIERRE_CAJA (1) a USUARIO (N) — [N:1]**
  * *Cardinalidad:* `1:N` (Un usuario realiza de 0 a N cierres de caja; un cierre es ejecutado por 1 usuario).

---

## 5. Restricciones e Integridad de Datos

### Restricciones de Dominio y Validación por Triggers (`MySQL 5.7`)
- **Validación de Precios y Costos:** Implementado mediante triggers `BEFORE INSERT` / `BEFORE UPDATE` que lanzan `SIGNAL SQLSTATE '45000'` si `precio_venta <= 0` o si los costos/stocks iniciales son negativos.
- **Control de Stock No Negativo:** Disparadores que aseguran que el `stock_actual` de un producto nunca baje de 0 durante las ventas (evitando sobreventa).
- **Consistencia en Cantidades y Montos:** `cantidad > 0`, `cantidad_empaques > 0`, `unidades_por_empaque > 0`, y `monto > 0`.

### Restricciones de Unicidad (`UNIQUE`) y Obligatoriedad (`NOT NULL`)
- **`NOT NULL`:** Estricto en llaves foráneas, fechas, cantidades y montos monetarios.
- **`UNIQUE`:** Aplicado en nombres de categorías, nombres de productos, nombres de usuarios, métodos de pago y nombres de proveedores para mantener la consistencia BCNF.

### Ciclos de Vida y Políticas de Eliminación (`ON DELETE`)
- **Por Composición (Cascada estricta):** 
  * `DETALLE_VENTA`, `PAGO_VENTA` y `DETALLE_COMPRA` dependen de sus tablas maestras mediante borrado controlado.
- **Por Agregación (Restricción de integridad):**
  * `ON DELETE RESTRICT` en relaciones clave como `CATEGORIA` hacia `PRODUCTO`, `PRODUCTO` hacia `DETALLE_VENTA` / `DETALLE_COMPRA`, y `PROVEEDOR` hacia `COMPRA`. Esto garantiza que no se pueda eliminar accidentalmente ningún registro maestro que posea historial transaccional o contable activo.
