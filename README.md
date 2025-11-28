# Historias-Usuarios — Proyecto ETL y Dashboard

Descripción
-----------
Proyecto de ejemplo que implementa un pipeline ETL para ventas, desde la capa RAW (bronze) hasta un modelo estrella (gold) preparado para visualización y análisis.

Estructura del repositorio
-------------------------
Root del proyecto contiene carpetas clave:

- `data/raw/` — Datos crudos (CSV) — `ventas.csv`.
- `data/processed/` — Archivos procesados (se mantiene `.gitkeep`).
- `src/` — Código fuente:
	- `src/config/db_connection.py` — conexión a PostgreSQL usando variables de entorno y `python-dotenv`.
	- `src/etl/` — scripts ETL:
		- `setup_db.py` — crea los esquemas y estructuras DDL iniciales (sql/0_setup/00_init_db.sql).
		- `load_bronze.py` — carga el CSV crudo a `bronze.ventas_raw`.
		- `transform_silver.py` — aplica limpieza y transformación a la capa `silver`.
		- `transform_gold.py` — transforma y carga el esquema `gold` (modelo estrella).
	- `src/visualization/` — utilidades para visualización (ej. `plot_sales.py`).
- `sql/` — scripts SQL:
	- `0_setup/` — `00_init_db.sql` (crea esquemas `bronze`, `silver`, `gold`).
	- `1_bronze/`, `2_silver/`, `3_gold/` — scripts para crear tablas y cargar datos en cada capa.
- `notebooks/` — Notebooks Jupyter para ejecutar pipelines y visualizar KPIs:
	- `1.0-pipeline_etl.ipynb` — notebook para ejecutar el pipeline ETL.
	- `2.0-dashboard_kpis.ipynb` — notebook para análisis y visualización.

Requisitos y preparación
------------------------
1. Configura un entorno Python (recomendado `venv`):

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requeriments.txt
```

2. Crea un archivo `.env` en la raíz del proyecto con la conexión a la base de datos. Ejemplo minimal:

```env
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=historias_db
```

3. Asegúrate de que PostgreSQL esté ejecutándose y accesible con los valores anteriores.

Inicializar base de datos (DDL)
-----------------------------
1. Crear esquemas y estructuras básicas (el script pedirá confirmación):

```bash
python3 src/etl/setup_db.py
```

2. Verifica que los esquemas `bronze`, `silver`, `gold` existan en tu base de datos.

Cargar la capa BRONZE
---------------------
El siguiente script carga `data/raw/ventas.csv` a la tabla `bronze.ventas_raw`:

```bash
python3 src/etl/load_bronze.py
```

Si `ventas.csv` no existe en `data/raw/`, copia un CSV con el mismo formato con ese nombre o actualiza la ruta en el script.

Transformar a SILVER
---------------------
Ejecuta la limpieza y normalización de datos (tabla `silver.ventas_clean`, errores a `silver.ventas_error`):

```bash
python3 src/etl/transform_silver.py
```

Transformar a GOLD
------------------
Genera el modelo estrella (tablas `gold.dim_*` y `gold.fact_ventas`):

```bash
python3 src/etl/transform_gold.py
```

Usar los notebooks
------------------
- `notebooks/1.0-pipeline_etl.ipynb` — ejecuta y visualiza el pipeline ETL en pasos intermedios.
- `notebooks/2.0-dashboard_kpis.ipynb` — conecta al esquema `gold` y genera gráficos y métricas KPI.

Recomendación: Ejecuta los notebooks con `jupyter lab` o en VS Code y asegúrate de usar el `kernel` con el entorno virtual activo.

Notas sobre limpieza y comentarios
---------------------------------
- Eliminé emojis y comentarios excesivos en los scripts para mantener el código más neutral y profesional.
- Conservo explicaciones útiles (docstrings y comentarios que explican transformaciones y razones técnicas).

Buenas prácticas / Sugerencias
----------------------------
- No comitear archivos binarios ni datos crudos: los datos están en `.gitignore`.
- Para desarrollo, mantener un `venv` o `pyproject` y usar `requeriments.txt` para dependencias.
- Si deseas añadir tests o CI, puedes crear tests unitarios para las funciones transformadoras (ej. `clean_text_column`).

Contribuir
----------
1. Crea una rama con tus cambios.
2. Añade pruebas o ejemplos si aplicas cambios a las transformaciones.
3. Haz un PR con una descripción clara de los cambios.

Contacto
--------
Si necesitas ayuda adicional o quieres que haga cambios en el README (más instrucciones en español o inglés, comandos adicionalmente detallados o una configuración con Docker), dime cómo prefieres que lo actualice.

***
Archivo creado automáticamente por tarea de limpieza y documentación.

Historias de Usuario (HUs)
-------------------------
Este proyecto se diseñó para cumplir las siguientes historias de usuario (HU). A continuación se describe cómo y dónde (en el repo) se implementa cada HU, cómo ejecutarlo y cómo validarlo.

HU 1: Conexión y carga de datos desde PostgreSQL
------------------------------------------------
- Rol/Intención: Como test/usuario del proyecto, debo poder conectar el pipeline al motor de PostgreSQL y cargar los datos brutos para que el pipeline ETL pueda procesarlos.
- Implementación:
	- Archivo de conexión: `src/config/db_connection.py` (función `get_db_engine()` que usa `.env`).
	- Carga a la capa BRONZE: `src/etl/load_bronze.py` (lee `data/raw/ventas.csv`, crea tablas con SQL de `sql/1_bronze/01_create_table_raw.sql` y carga con `pandas.to_sql`).
- Comandos:
	- Crear esquemas e inicializar BD: `python3 src/etl/setup_db.py`
	- Cargar CSV a DB: `python3 src/etl/load_bronze.py`
- Validación:
	- Verificar la tabla creada y el número de registros:
		```sql
		SELECT COUNT(*) FROM bronze.ventas_raw;
		SELECT * FROM bronze.ventas_raw LIMIT 5;
		```
	- Si los resultados muestran filas y columnas correctamente, HU 1 está satisfecha.

HU 2: Limpieza y normalización de datos
---------------------------------------
- Rol/Intención: Como responsable del dato, quiero limpiar y normalizar los registros para que estén listos para análisis (nombres de columnas, tipos, valores nulos, formatos de fecha y correcciones por OCR u otros errores).
- Implementación:
	- `src/etl/transform_silver.py` incluye la función `clean_text_column()` y el pipeline que transforma los campos, corrige errores comunes (p. ej. 'Percedero' -> 'Perecedero') y genera:
		- Tabla con registros limpios: `silver.ventas_clean`.
		- Tabla con registros en cuarentena: `silver.ventas_error`.
- Comandos:
	- Ejecutar: `python3 src/etl/transform_silver.py`.
- Validación:
	- Asegurarse de que la tabla `silver.ventas_clean` contiene datos con tipos apropiados: fechas, numéricos convertidos y strings normalizados.
	- Consultas recomendadas para validación:
		```sql
		SELECT COUNT(*) FROM silver.ventas_clean;
		SELECT COUNT(*) FROM silver.ventas_error;
		SELECT * FROM silver.ventas_error LIMIT 10;
		SELECT MIN(fecha), MAX(fecha) FROM silver.ventas_clean;
		```
	- Si la carga y las transformaciones se aplican y `ventas_clean` tiene filas limpias mientras `ventas_error` almacena los registros problemáticos, HU 2 está satisfecha.

HU 3: Análisis exploratorio con Python
--------------------------------------
- Rol/Intención: Como analista, quiero explorar los datos y generar gráficos para entender las tendencias de ventas y KPIs (ventas totales, margen bruto, ticket promedio, etc.).
- Implementación:
	- Notebooks: `notebooks/2.0-dashboard_kpis.ipynb` (contiene queries, agregaciones y gráficas predefinidas).
	- Utilidades: `src/visualization/plot_sales.py` (scripts y funciones reutilizables para visualización si es necesario).
- Comandos:
	- Abrir el notebook: `jupyter lab` o abrir el notebook en VS Code y ejecutar celdas.
- Validación:
	- Revisar que las gráficas y valores resumen (Total Ventas, Margen Bruto, Ticket Promedio) se derivan del esquema `gold` o `silver` según corresponda.
	- Comandos rápidos para verificar desde Python:
		```python
		from src.config.db_connection import get_db_engine
		import pandas as pd
		engine = get_db_engine()
		df = pd.read_sql('SELECT * FROM gold.fact_ventas LIMIT 5', engine)
		print(df.head())
		```
	- Si el notebook carga datos y visualiza KPI sin errores, HU 3 está satisfecha.

HU 4: Conexión Power BI con PostgreSQL (RiwiVentas.sql)
------------------------------------------------------
- Rol/Intención: Como analista, quiero conectar Power BI al motor PostgreSQL con el conjunto de datos preparado para que las herramientas BI consigan datos gobernados y confiables.
- Implementación:
	- Transformación a GOLD con `src/etl/transform_gold.py`. El script ejecuta los SQL de `sql/3_gold/` para crear tablas dimensionales y la tabla de hechos (`gold.fact_ventas`).
	- Conexión Power BI: usar las credenciales definidas en `.env` (o credenciales de lectura) para apuntar a la base de datos que contiene el esquema `gold`.
- Pasos en Power BI Desktop:
	1. Abrir Power BI Desktop -> "Obtener datos" -> "PostgreSQL".
	2. Introducir `server` (host) y `database` (DB_NAME). Elegir autenticación y credenciales.
	3. Seleccionar tablas `gold.dim_*` y `gold.fact_ventas` (o usar vista/materialización apropiada).
	4. Cargar o usar DirectQuery, según preferencias y tamaño del dataset.
- Validación:
	- En Power BI verás las tablas `gold` con filas y columnas correctas.
	- Ejecuta una visual rápida con "Total de ventas (ventas_totales)" para comprobar que Power BI muestra los mismos números que la consulta SQL local.
	- Si Power BI puede consultar `gold.fact_ventas` y mostrar datos, HU 4 está satisfecha.

HU 5: Creación de dashboards en Power BI
---------------------------------------
- Rol/Intención: Como analista, quiero tener dashboards interactivos que faciliten la toma de decisiones (KPIs, top productos, ventas por ciudad/canal, evolución en el tiempo).
- Implementación / Recomendación:
	- KPIs a mostrar: Ventas Totales, Margen Bruto, Ticket Promedio, Transacciones (nº de ventas), Top Productos, Ventas por Categoría y por Ciudad/Canal, Tendencia de Ventas Diarias.
	- Guardar capturas de los dashboards en `powerbi/` (o `powerbi/screenshots/`) para evidenciar el cumplimiento de la HU.
	- Uso de filtros: por periodo, ciudad, canal, categoría y producto.
- Validación:
	- El dashboard refleja correctamente los KPIs (números coinciden con queries SQL), y los visuales son interactivos.
	- Agregar capturas de pantalla en `powerbi/` para documentación (ya que se pide evidencia visual en la HU).

Comprobaciones rápidas y ejemplos de consulta
--------------------------------------------
- Conexión a la BD desde Python:
	```bash
	python3 - <<'PY'
	from src.config.db_connection import get_db_engine
	get_db_engine()
	PY
	```
- Ejemplo de validación sobre `gold`:
	```sql
	SELECT COUNT(*) AS registros FROM gold.fact_ventas;
	SELECT SUM(ventas_totales) AS total_ventas FROM gold.fact_ventas;
	```

Notas finales
------------
- Si quieres incluir capturas de pantalla de Power BI, colócalas en `powerbi/screenshots/` y agrégalas al README si lo deseas.
- Si quieres que genere un archivo `.env.example` o limpie los outputs de los notebooks, puedo hacerlo en un siguiente paso.


