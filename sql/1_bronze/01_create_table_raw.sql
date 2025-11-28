/*
    Archivo: 01_create_table_raw.sql
    Capa: Bronze
    Descripción: Crea la tabla raw para ingesta directa.
    Nota: Todos los campos son TEXT para evitar fallos de casteo inicial.
          Los nombres de columnas replican el header del CSV original (aunque estén semánticamente incorrectos).
*/

CREATE TABLE IF NOT EXISTS bronze.ventas_raw (
    "Fecha"           TEXT, -- Contendrá datos de Ciudad
    "Producto"        TEXT, -- Contendrá datos de Fecha
    "Tipo_Producto"   TEXT, -- Contendrá datos de Producto
    "Cantidad"        TEXT, -- Contendrá datos de Tipo_Producto
    "Precio_Unitario" TEXT, -- Contendrá datos de Cantidad
    "Ciudad"          TEXT, -- Contendrá datos de Precio_Unitario
    "Pais"            TEXT, -- Contendrá datos de Canal/Tipo_Venta
    "Tipo_Venta"      TEXT, -- Contendrá datos de Tipo_Cliente
    "Tipo_Cliente"    TEXT, -- Contendrá datos de Descuento
    "Descuento"       TEXT, -- Contendrá datos de Costo_Envio?
    "Costo_Envio"     TEXT  -- Contendrá datos de Ventas_Totales?
);

COMMENT ON TABLE bronze.ventas_raw IS 'Tabla contenedora del CSV crudo con headers desfasados';