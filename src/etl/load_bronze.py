import sys
import os
import pandas as pd
from sqlalchemy import text

# Agregamos el proyecto raíz al path para importar `src.config`
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.config.db_connection import get_db_engine

def create_tables_raw():
    engine = get_db_engine()

    sql_raw = os.path.join(os.path.dirname(__file__), '../../sql/1_bronze/')
    files = ['01_create_table_raw.sql']

    try: 
        with engine.connect() as conn: 
            for f in files:
                path = os.path.join(sql_raw, f)
                with open(path, 'r', encoding='utf-8') as sql_file:
                    conn.execute(text(sql_file.read()))
                    conn.commit()

        print("¡Tablas creadas correctamente! ")            
    except Exception as e:
        print(f"Error creating the tables: {e}")
    
def load_raw_data():
    print("Iniciando carga a capa BRONZE...")
    
    # Definir rutas
    # Asume que ejecutas desde la raíz o que la estructura es fija
    base_dir = os.path.dirname(os.path.abspath(__file__)) # Carpeta src/etl
    csv_path = os.path.join(base_dir, '../../data/raw/ventas.csv')
    
    if not os.path.exists(csv_path):
        print(f"No se encontró el archivo: {csv_path}")
        return

    # Obtener conexión
    engine = get_db_engine()

    # Crear tablas
    print("Creando tablas en Bronce...")
    create_tables_raw()

    try:
        # Leer CSV con Pandas
        # Leemos todo como string (dtype=str) para replicar el comportamiento de 
        # "todo VARCHAR" y evitar errores de conversión automática de Pandas
        print(f"Leyendo archivo CSV desde: {csv_path}")
        df = pd.read_csv(csv_path, dtype=str)
        
        print(f"   -> Filas encontradas: {len(df)}")
        print(f"   -> Columnas detectadas: {list(df.columns)}")

        # Cargar a PostgreSQL
        # Usamos el esquema 'bronze' y la tabla 'ventas_raw'
        print("Guardando en base de datos (Schema: bronze)...")
        
        # Opcional: Truncar tabla antes de cargar para asegurar limpieza
        with engine.connect() as conn:
            conn.execute(text("TRUNCATE TABLE bronze.ventas_raw"))
            conn.commit()
            
        # Inserción masiva
        # 'chunksize' ayuda a no saturar la memoria si el archivo es grande
        df.to_sql(
            name='ventas_raw',
            con=engine,
            schema='bronze',
            if_exists='append', # Ya truncamos arriba, así que agregamos
            index=False,        # No queremos cargar el índice del DataFrame
            chunksize=1000      # Inserta de a 1000 filas
        )
        
        print("Carga a BRONZE completada exitosamente.")

    except Exception as e:
        print(f"Error durante el proceso ETL: {e}")

if __name__ == "__main__":
    load_raw_data()