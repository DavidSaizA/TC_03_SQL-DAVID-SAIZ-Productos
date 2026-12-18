"""Fase 1: crear el dataset y las 7 tablas del modelo Adixon Productos."""

from google.cloud import bigquery
from bq_config import PROJECT_ID, DATASET_ID, BQ_LOCATION
from bq_client import obtener_cliente

SCHEMAS = {
    "categories": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("description", "STRING"),
    ],
    "customers": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("email", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("country", "STRING"),
        bigquery.SchemaField("city", "STRING"),
        bigquery.SchemaField("acquisition_channel", "STRING"),
        bigquery.SchemaField("signup_date", "DATE"),
    ],
    "products": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("category_id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("name", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("price", "FLOAT64", mode="REQUIRED"),
        bigquery.SchemaField("cost", "FLOAT64", mode="REQUIRED"),
        bigquery.SchemaField("stock", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("active", "BOOL"),
    ],
    "orders": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("customer_id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("status", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("shipping_country", "STRING"),
        bigquery.SchemaField("shipping_city", "STRING"),
        bigquery.SchemaField("order_date", "DATE", mode="REQUIRED"),
        bigquery.SchemaField("shipped_date", "DATE"),
        bigquery.SchemaField("delivered_date", "DATE"),
    ],
    "order_items": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("order_id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("product_id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("quantity", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("unit_price", "FLOAT64", mode="REQUIRED"),
        bigquery.SchemaField("discount", "FLOAT64"),
    ],
    "payments": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("order_id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("method", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("status", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("amount", "FLOAT64", mode="REQUIRED"),
        bigquery.SchemaField("payment_date", "DATE", mode="REQUIRED"),
    ],
    "reviews": [
        bigquery.SchemaField("id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("order_item_id", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("rating", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("comment", "STRING"),
        bigquery.SchemaField("review_date", "DATE", mode="REQUIRED"),
    ],
}

# Orden que respeta las dependencias FK: primero las que no dependen de nadie
ORDEN_CREACION = [
    "categories", "customers", "products",
    "orders", "order_items", "payments", "reviews",
]


def crear_dataset(client: bigquery.Client) -> None:
    dataset_ref = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset_ref.location = BQ_LOCATION
    dataset = client.create_dataset(dataset_ref, exists_ok=True)
    print(f"Dataset listo: {dataset.dataset_id}")


def crear_tablas(client: bigquery.Client) -> None:
    for nombre_tabla in ORDEN_CREACION:
        table_ref = f"{PROJECT_ID}.{DATASET_ID}.{nombre_tabla}"
        table = bigquery.Table(table_ref, schema=SCHEMAS[nombre_tabla])
        table = client.create_table(table, exists_ok=True)
        print(f"Tabla lista: {table.table_id} ({len(table.schema)} columnas)")


def verificar(client: bigquery.Client) -> list[str]:
    tablas = list(client.list_tables(f"{PROJECT_ID}.{DATASET_ID}"))
    print(f"Tablas en el dataset '{DATASET_ID}': {len(tablas)}")
    for t in tablas:
        print(f"  - {t.table_id}")
    return [t.table_id for t in tablas]


def ejecutar_setup() -> None:
    client = obtener_cliente()
    print(f"Conectado a proyecto: {PROJECT_ID}")
    crear_dataset(client)
    crear_tablas(client)
    verificar(client)


if __name__ == "__main__":
    ejecutar_setup()