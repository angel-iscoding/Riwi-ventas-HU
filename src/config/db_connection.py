import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Cargar variables de entorno desde el archivo .env
load_dotenv()

def get_db_engine():
    """
    Crea y devuelve un engine de SQLAlchemy configurado.
    """
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    dbname = os.getenv("DB_NAME")

    # Construir cadena de conexión para PostgreSQL
    # Formato: postgresql+psycopg2://user:password@host:port/dbname
    connection_string = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}"
    
    try:
        engine = create_engine(connection_string)
        # Probamos una conexión rápida
        with engine.connect() as conn:
            print("Conexión a base de datos exitosa.")
        return engine
    except Exception as e:
        print(f"Error conectando a la base de datos: {e}")
        raise e
    
if __name__ == "__main__":
    get_db_engine()