import sys
import os
from sqlalchemy import text

# Agregamos el proyecto raíz al path del sistema para importar `src.config`
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.config.db_connection import get_db_engine

def initialize_database():
    print("Iniciando configuración de Base de Datos...")
    
    # Obtener conexión
    try:
        engine = get_db_engine()
    except Exception as e:
        print("No se pudo conectar a la BD. Revisa tu archivo .env")
        return

    # Ubicar el archivo SQL
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sql_path = os.path.join(base_dir, '../../sql/0_setup/00_init_db.sql')

    if not os.path.exists(sql_path):
        print(f"Error: No se encontró el archivo SQL en: {sql_path}")
        return

    # Leer y ejecutar
    try:
        print(f"Leyendo script: {os.path.basename(sql_path)}")
        with open(sql_path, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        print("Ejecutando sentencias DDL (Creación de Esquemas)...")
        with engine.connect() as conn:
            # SQLAlchemy puede requerir que el script no tenga transacciones complejas internas,
            # pero para CREATE SCHEMA funciona bien con text()
            conn.execute(text(sql_script))
            conn.commit()
            
        print("¡Infraestructura de Base de Datos creada exitosamente!")
        print("   -> Esquemas 'bronze', 'silver' y 'gold' listos.")

    except Exception as e:
        print(f"Error durante la inicialización: {e}")

if __name__ == "__main__":
    # Advertencia de seguridad simple
    print("ADVERTENCIA: Esto borrará y recreará los esquemas (bronze, silver, gold).")
    confirm = input("¿Deseas continuar? (y/n): ")
    if confirm.lower() == 'y':
        initialize_database()
    else:
        print("Operación cancelada.")