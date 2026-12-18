# TC_03_SQL — David Saiz — Productos

Entrega del ejercicio **TC_03_SQL**. Tiene dos partes independientes: una investigación SQL sobre SQLite (SQL Murder Mystery) y el modelo relacional en tercera forma normal de **Adixon Productos**, creado y cargado en BigQuery.

## Parte I — SQL Murder Mystery

Investigación de un asesinato ocurrido el 15 de enero de 2018 en SQL City. El notebook consulta la base SQLite del departamento de policía y documenta los pasos hasta identificar al culpable y a quien contrató el crimen.

El notebook abre la base con la ruta relativa `data/sql-murder-mystery.db`, así que hay que ejecutarlo desde `parte_1_sql_murder_mystery/`.

## Parte II — Modelo relacional en BigQuery (Adixon Productos)

Modelo de una tienda de productos tecnológicos, normalizado a **3FN**, con siete tablas:

| Tabla | Papel |
| --- | --- |
| `customers` | Clientes |
| `categories` | Categorías de producto |
| `products` | Catálogo (cada producto pertenece a una categoría) |
| `orders` | Pedidos (cada pedido pertenece a un cliente) |
| `order_items` | Líneas de pedido: resuelve la relación muchos a muchos entre pedidos y productos, y guarda el precio congelado en el momento de la compra |
| `payments` | Pagos de cada pedido |
| `reviews` | Valoraciones ligadas a una línea de pedido (solo quien compró puede opinar) |

La justificación de la normalización está en [`parte_2_modelo_bigquery/normalizacion.md`](parte_2_modelo_bigquery/normalizacion.md).

Los notebooks viven en `parte_2_modelo_bigquery/notebooks/` y añaden `../scripts` a `sys.path` (`Path.cwd().parent / "scripts"`). Hay que ejecutarlos con el directorio de trabajo en esa carpeta de notebooks. `bq_config.py` resuelve la raíz del repositorio como el padre de `parte_2_modelo_bigquery/` (`Path(__file__).resolve().parents[2]`), y a partir de ahí localiza el JSON de la cuenta de servicio.

## Diagrama entidad-relación

![Diagrama ER de Adixon Productos](parte_2_modelo_bigquery/diagrama_er.png)

## Estructura del repositorio

```
.
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── parte_1_sql_murder_mystery/
│   ├── sql_murder_mystery.ipynb
│   └── data/
│       └── sql-murder-mystery.db
└── parte_2_modelo_bigquery/
    ├── diagrama_er.png
    ├── normalizacion.md
    ├── notebooks/
    │   ├── 01_setup_bigquery.ipynb
    │   ├── 02_generacion_datos.ipynb
    │   └── 03_queries_verificacion.ipynb
    └── scripts/
        ├── bq_config.py
        ├── bq_client.py
        ├── setup_bigquery.py
        └── generate_data.py
```

## Cómo ejecutarlo

Hace falta Python 3.10 o superior.

### Dependencias

Desde la raíz del repositorio:

```bash
python -m venv .venv
source .venv/bin/activate   # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` recoge lo que importan los scripts y los notebooks:

- `pandas` — DataFrames y lectura de SQLite
- `python-dotenv` — carga de `.env` en `bq_config.py`
- `google-cloud-bigquery` — cliente de BigQuery
- `google-auth` — credenciales de cuenta de servicio (`google.oauth2.service_account`)
- `Faker` — datos sintéticos de Adixon Productos

`sqlite3` forma parte de la biblioteca estándar.

El notebook de verificación convierte los resultados con `to_dataframe()`. Esa llamada exige además `db-dtypes` y `pyarrow`, aunque ningún archivo las importa por nombre:

```bash
pip install db-dtypes pyarrow
```

### Variables de entorno

`parte_2_modelo_bigquery/scripts/bq_config.py` lee tres variables. Copia `.env.example` a `.env` en la **raíz del repositorio** y rellena los valores en local. No subas `.env` ni el JSON de la cuenta de servicio: `.gitignore` excluye ambos.

| Variable | Uso |
| --- | --- |
| `GCP_PROJECT_ID` | Proyecto de Google Cloud |
| `BQ_DATASET_ID` | Dataset de BigQuery donde se crean las siete tablas |
| `GOOGLE_APPLICATION_CREDENTIALS` | Ruta al JSON de la cuenta de servicio, **relativa a la raíz del repositorio** |

La región del dataset no es una variable de entorno: `bq_config.py` fija `BQ_LOCATION = "EU"`.

Ejemplo de forma, sin valores reales:

```bash
GCP_PROJECT_ID=
BQ_DATASET_ID=
GOOGLE_APPLICATION_CREDENTIALS=
```

`load_dotenv()` busca `.env` subiendo desde `parte_2_modelo_bigquery/scripts/`, así que el archivo de la raíz sirve tanto para los notebooks como para los scripts.

### Parte I

Con el directorio de trabajo en la carpeta del notebook:

```bash
cd parte_1_sql_murder_mystery
jupyter notebook sql_murder_mystery.ipynb
```

La base tiene que quedar en `parte_1_sql_murder_mystery/data/sql-murder-mystery.db`.

### Parte II

Orden: crear el dataset y las tablas, generar y cargar los datos, y después lanzar las consultas de verificación.

Desde los notebooks (directorio de trabajo `parte_2_modelo_bigquery/notebooks/`):

1. `01_setup_bigquery.ipynb`
2. `02_generacion_datos.ipynb`
3. `03_queries_verificacion.ipynb`

O desde los scripts, que hacen lo mismo que los dos primeros notebooks:

```bash
cd parte_2_modelo_bigquery/scripts
python setup_bigquery.py
python generate_data.py
```

La generación usa semillas fijas (`random.seed(42)` y `Faker.seed(42)`): 500 clientes, 120 productos y 2000 pedidos.
