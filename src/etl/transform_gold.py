import sys
import os
from sqlalchemy import text

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from src.config.db_connection import get_db_engine

def run_gold_transformation():
    print("Iniciando transformación a capa GOLD (Modelo Estrella)...")
    engine = get_db_engine()
    
    sql_dir = os.path.join(os.path.dirname(__file__), '../../sql/3_gold/')
    files = ['01_create_star_schema.sql', '02_populate_gold.sql']

    try:
        with engine.connect() as conn:
            for f in files:
                path = os.path.join(sql_dir, f)
                print(f"    Ejecutando: {f}")
                with open(path, 'r', encoding='utf-8') as sql_file:
                    conn.execute(text(sql_file.read()))
                    conn.commit()
        
        print("Modelo Estrella creado exitosamente en esquema 'gold'.")
        print("   -> Listo para conectar Power BI.")

    except Exception as e:
        print(f"Error en Gold ETL: {e}")

if __name__ == "__main__":
    run_gold_transformation()