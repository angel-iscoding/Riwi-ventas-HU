import sys
import os
import pandas as pd
import numpy as np # Necesario para manejar nulos reales
import json
from sqlalchemy import text

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from src.config.db_connection import get_db_engine

def clean_text_column(series):
    """
    Limpieza profunda V2:
    1. Maneja nulos correctamente (evita "None" o "nan" como texto).
    2. Elimina basura con regex agresivo.
    3. Normaliza espacios y casing.
    """
    # 1. Convertir a string, pero los nulos reales mantenerlos aparte o tratarlos
    # Usamos fillna('') para que los nulos sean strings vacíos temporalmente
    s = series.fillna('').astype(str)
    
    # 2. Quitar caracteres basura (agregamos más símbolos por si acaso)
    s = s.str.replace(r'[#@*!$%&?]', '', regex=True)
    
    # 3. Quitar guiones bajos
    s = s.str.replace('_', ' ', regex=False)
    
    # 4. Quitar espacios extra a los lados y en el medio
    s = s.str.strip().str.replace(r'\s+', ' ', regex=True)
    
    # 5. Formato Título (Barcelona, Tienda Física)
    s = s.str.title()
    
    # 6. Revertir strings vacíos o "Nan"/"None" a nulo real de Numpy/Pandas
    s = s.replace(['', 'Nan', 'None'], np.nan)
    
    return s

def run_silver_pipeline():
    print("Iniciando pipeline de calidad V3 (limpieza)...")
    engine = get_db_engine()

    try:
        # Setup
        print("Reiniciando tablas Silver...")
        sql_path = os.path.join(os.path.dirname(__file__), '../../sql/2_silver/01_create_silver_tables.sql')
        with open(sql_path, 'r') as f:
            with engine.connect() as conn:
                conn.execute(text(f.read()))
                conn.commit()

        # Extracción
        print("Leyendo datos crudos...")
        df_raw = pd.read_sql("SELECT * FROM bronze.ventas_raw", engine)

        # Transformación
        print("Aplicando limpieza de contenido...")
        df_silver = pd.DataFrame()

        # A. LIMPIEZA DE TEXTO
        
        # Header 'Fecha' -> Ciudad
        df_silver['ciudad'] = clean_text_column(df_raw['Fecha'])
        
        # Header 'Tipo_Producto' -> Producto
        df_silver['producto'] = clean_text_column(df_raw['Tipo_Producto'])
        
        # Header 'Cantidad' -> Tipo Producto (Categoría)
        temp_cat = clean_text_column(df_raw['Cantidad'])
        
        # CORRECCIONES ESPECÍFICAS (Hard-fixes)
        # Arreglamos 'Percedero' y también 'Iacteo' (error de OCR común I vs L)
        df_silver['tipo_producto'] = (temp_cat
                                      .str.replace('Percedero', 'Perecedero', regex=False)
                                      .str.replace('Iacteo', 'Lacteo', regex=False)
                                      .str.replace('Iácteo', 'Lácteo', regex=False))
        
        # Header 'Pais' -> Tipo Venta / Canal
        df_silver['tipo_venta'] = clean_text_column(df_raw['Pais'])
        
        # Header 'Tipo_Venta' -> Tipo Cliente
        df_silver['tipo_cliente'] = clean_text_column(df_raw['Tipo_Venta'])

        # B. CASTEO DE DATOS
        
        # Header 'Producto' -> Fecha
        df_silver['fecha'] = pd.to_datetime(df_raw['Producto'], errors='coerce')

        # Header 'Precio_Unitario' -> Cantidad
        df_silver['cantidad'] = pd.to_numeric(df_raw['Precio_Unitario'], errors='coerce')
        
        # Header 'Ciudad' -> Precio Unitario
        df_silver['precio_unitario'] = pd.to_numeric(df_raw['Ciudad'], errors='coerce')

        # Resto de numéricos
        df_silver['descuento'] = pd.to_numeric(df_raw['Tipo_Cliente'], errors='coerce') 
        df_silver['costo_envio'] = pd.to_numeric(df_raw['Descuento'], errors='coerce')    
        df_silver['ventas_totales'] = pd.to_numeric(df_raw['Costo_Envio'], errors='coerce') 

        # Cuarentena
        print("Auditando calidad...")
        mask_error = (
            df_silver['fecha'].isna() | 
            df_silver['cantidad'].isna() | 
            df_silver['precio_unitario'].isna()
        )

        df_clean = df_silver[~mask_error].copy()
        df_quarantine = df_silver[mask_error].copy()

        # Preparar errores
        raw_errors = df_raw.loc[df_quarantine.index]
        df_quarantine_final = pd.DataFrame()
        df_quarantine_final['registro_raw'] = raw_errors.apply(lambda x: x.to_json(), axis=1)
        df_quarantine_final['motivo_error'] = 'Fallo de tipo o fecha inválida'

        # Carga
        with engine.connect() as conn:
            if not df_clean.empty:
                print(f"Guardando {len(df_clean)} registros limpios...")
                df_clean.to_sql('ventas_clean', engine, schema='silver', if_exists='append', index=False, chunksize=5000)
            
            if not df_quarantine_final.empty:
                print(f"Cuarentena: {len(df_quarantine_final)} registros defectuosos.")
                df_quarantine_final.to_sql('ventas_error', engine, schema='silver', if_exists='append', index=False)

        print("Limpieza finalizada.")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    run_silver_pipeline()