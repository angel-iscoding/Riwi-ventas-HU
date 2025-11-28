/*
    Archivo: 02_populate_gold.sql
    Capa: Gold
    Descripción: ETL intra-base de datos (Silver -> Gold).
*/

TRUNCATE TABLE gold.fact_ventas CASCADE;
TRUNCATE TABLE gold.dim_tiempo CASCADE;
TRUNCATE TABLE gold.dim_producto CASCADE;
TRUNCATE TABLE gold.dim_ubicacion CASCADE;
TRUNCATE TABLE gold.dim_cliente CASCADE;
-- Reiniciamos secuencias de IDs
ALTER SEQUENCE gold.dim_producto_producto_id_seq RESTART WITH 1;
ALTER SEQUENCE gold.dim_ubicacion_ubicacion_id_seq RESTART WITH 1;
ALTER SEQUENCE gold.dim_cliente_cliente_id_seq RESTART WITH 1;

-- ---------------------------------------------------------
-- 1. Poblar Dimensión TIEMPO (Generación automática)
-- ---------------------------------------------------------
INSERT INTO gold.dim_tiempo (fecha_id, fecha, anio, mes, dia, trimestre, nombre_mes, dia_semana)
SELECT DISTINCT
    TO_CHAR(fecha, 'YYYYMMDD')::INTEGER as fecha_id,
    fecha,
    EXTRACT(YEAR FROM fecha),
    EXTRACT(MONTH FROM fecha),
    EXTRACT(DAY FROM fecha),
    EXTRACT(QUARTER FROM fecha),
    TO_CHAR(fecha, 'Month'),
    TO_CHAR(fecha, 'Day')
FROM silver.ventas_clean
WHERE fecha IS NOT NULL;

-- ---------------------------------------------------------
-- 2. Poblar Dimensiones Categóricas
-- ---------------------------------------------------------

-- Producto
INSERT INTO gold.dim_producto (nombre_producto, categoria)
SELECT DISTINCT producto, tipo_producto 
FROM silver.ventas_clean
WHERE producto IS NOT NULL;

-- Ubicación (Ciudad + Canal)
INSERT INTO gold.dim_ubicacion (ciudad, tipo_venta)
SELECT DISTINCT ciudad, tipo_venta 
FROM silver.ventas_clean
WHERE ciudad IS NOT NULL;

-- Cliente
INSERT INTO gold.dim_cliente (tipo_cliente)
SELECT DISTINCT tipo_cliente 
FROM silver.ventas_clean
WHERE tipo_cliente IS NOT NULL;

-- ---------------------------------------------------------
-- 3. Poblar FACT TABLE
-- ---------------------------------------------------------
INSERT INTO gold.fact_ventas (
    venta_id, fecha_id, producto_id, ubicacion_id, cliente_id, 
    cantidad, precio_unitario, descuento, costo_envio, ventas_totales
)
SELECT 
    s.ventas_id,
    TO_CHAR(s.fecha, 'YYYYMMDD')::INTEGER, -- FK Tiempo
    dp.producto_id,                        -- FK Producto
    du.ubicacion_id,                       -- FK Ubicación
    dc.cliente_id,                         -- FK Cliente
    s.cantidad,
    s.precio_unitario,
    s.descuento,
    s.costo_envio,
    s.ventas_totales
FROM silver.ventas_clean s
-- Hacemos JOINs para recuperar los IDs generados en las dimensiones
LEFT JOIN gold.dim_producto dp ON s.producto = dp.nombre_producto AND s.tipo_producto = dp.categoria
LEFT JOIN gold.dim_ubicacion du ON s.ciudad = du.ciudad AND s.tipo_venta = du.tipo_venta
LEFT JOIN gold.dim_cliente dc ON s.tipo_cliente = dc.tipo_cliente;