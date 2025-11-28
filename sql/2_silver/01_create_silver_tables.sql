/*
    Archivo: 01_create_silver_tables.sql
    Descripción: Prepara la capa Silver con el patrón de Cuarentena.
*/

-- 1. Tabla LIMPIA (Destination)
DROP TABLE IF EXISTS silver.ventas_clean;
CREATE TABLE silver.ventas_clean (
    ventas_id       SERIAL PRIMARY KEY,
    ciudad          VARCHAR(100),
    fecha           DATE,
    producto        VARCHAR(100),
    tipo_producto   VARCHAR(50),
    cantidad        INTEGER,
    precio_unitario NUMERIC(10, 2),
    tipo_venta      VARCHAR(50),
    tipo_cliente    VARCHAR(50),
    descuento       NUMERIC(5, 2),
    costo_envio     NUMERIC(10, 2),
    ventas_totales  NUMERIC(12, 2)
);

-- 2. Tabla DE ERRORES (Quarantine)
DROP TABLE IF EXISTS silver.ventas_error;
CREATE TABLE silver.ventas_error (
    error_id        SERIAL PRIMARY KEY,
    fecha_carga     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    motivo_error    TEXT,
    registro_raw    JSONB -- Aquí guardaremos la fila original completa
);

COMMENT ON TABLE silver.ventas_clean IS 'Datos validados y casteados correctamente';
COMMENT ON TABLE silver.ventas_error IS 'Datos que fallaron la validación de tipos';