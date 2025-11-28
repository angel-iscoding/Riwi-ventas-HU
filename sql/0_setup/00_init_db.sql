/*
    Archivo: 00_init_db.sql
    Descripción: Inicializa la estructura de esquemas para la arquitectura de medallón.
    Autor: Analista de Datos
    Fecha: 2025-11-27
*/

-- ==========================================
-- 1. CAPA BRONZE (Datos Crudos / Raw)
-- ==========================================
-- Eliminamos el esquema si existe para reiniciar (útil en desarrollo)
DROP SCHEMA IF EXISTS bronze CASCADE;

-- Creamos el esquema para la ingesta directa del CSV
CREATE SCHEMA bronze;

COMMENT ON SCHEMA bronze IS 'Capa de almacenamiento de datos crudos sin procesar (Raw Data)';


-- ==========================================
-- 2. CAPA SILVER (Datos Limpios / Trusted)
-- ==========================================
DROP SCHEMA IF EXISTS silver CASCADE;

CREATE SCHEMA silver;

COMMENT ON SCHEMA silver IS 'Capa de datos limpios, tipados y normalizados';


-- ==========================================
-- 3. CAPA GOLD (Datos de Negocio / Refined)
-- ==========================================
DROP SCHEMA IF EXISTS gold CASCADE;

CREATE SCHEMA gold;

COMMENT ON SCHEMA gold IS 'Capa de modelos dimensionales (Estrella) lista para Power BI';


-- ==========================================
-- VERIFICACIÓN (Opcional)
-- ==========================================
-- Muestra los esquemas creados
SELECT schema_name 
FROM information_schema.schemata 
WHERE schema_name IN ('bronze', 'silver', 'gold');