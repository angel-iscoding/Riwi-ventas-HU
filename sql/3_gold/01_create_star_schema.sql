/*
    Archivo: 01_create_star_schema.sql
    Capa: Gold
    Descripción: DDL para el Modelo Estrella (Dimensiones y Hechos).
*/

-- 1. Dimensión Tiempo (Calendario)
DROP TABLE IF EXISTS gold.dim_tiempo CASCADE;
CREATE TABLE gold.dim_tiempo (
    fecha_id    INTEGER PRIMARY KEY, -- Formato YYYYMMDD (ej. 20251030)
    fecha       DATE,
    anio        INTEGER,
    mes         INTEGER,
    dia         INTEGER,
    trimestre   INTEGER,
    nombre_mes  VARCHAR(20),
    dia_semana  VARCHAR(20)
);

-- 2. Dimensión Producto
DROP TABLE IF EXISTS gold.dim_producto CASCADE;
CREATE TABLE gold.dim_producto (
    producto_id     SERIAL PRIMARY KEY,
    nombre_producto VARCHAR(100),
    categoria       VARCHAR(50) -- Viene de tipo_producto
);

-- 3. Dimensión Ubicación/Canal
DROP TABLE IF EXISTS gold.dim_ubicacion CASCADE;
CREATE TABLE gold.dim_ubicacion (
    ubicacion_id SERIAL PRIMARY KEY,
    ciudad       VARCHAR(100),
    tipo_venta   VARCHAR(50) -- Online, Física, etc.
);

-- 4. Dimensión Cliente
DROP TABLE IF EXISTS gold.dim_cliente CASCADE;
CREATE TABLE gold.dim_cliente (
    cliente_id   SERIAL PRIMARY KEY,
    tipo_cliente VARCHAR(50) -- Minorista, Mayorista, etc.
);

-- 5. Tabla de Hechos (Fact Table)
DROP TABLE IF EXISTS gold.fact_ventas CASCADE;
CREATE TABLE gold.fact_ventas (
    venta_id        INTEGER PRIMARY KEY, -- Mantenemos el ID original de Silver
    fecha_id        INTEGER REFERENCES gold.dim_tiempo(fecha_id),
    producto_id     INTEGER REFERENCES gold.dim_producto(producto_id),
    ubicacion_id    INTEGER REFERENCES gold.dim_ubicacion(ubicacion_id),
    cliente_id      INTEGER REFERENCES gold.dim_cliente(cliente_id),
    
    -- Métricas
    cantidad        INTEGER,
    precio_unitario NUMERIC(10, 2),
    descuento       NUMERIC(5, 2),
    costo_envio     NUMERIC(10, 2),
    ventas_totales  NUMERIC(12, 2)
);