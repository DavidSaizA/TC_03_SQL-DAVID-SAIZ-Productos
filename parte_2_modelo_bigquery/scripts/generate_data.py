"""Fase 2: generación de datos sintéticos con Faker — Adixon Productos."""

import random
from datetime import timedelta

import pandas as pd
from faker import Faker
from google.cloud import bigquery

from bq_config import PROJECT_ID, DATASET_ID
from bq_client import obtener_cliente

fake = Faker("es_ES")
random.seed(42)
Faker.seed(42)

N_CUSTOMERS = 500
N_PRODUCTS = 120
N_ORDERS = 2000

CATEGORIAS = [
    ("Smartphones", "Teléfonos móviles inteligentes"),
    ("Laptops", "Ordenadores portátiles"),
    ("Tablets", "Tablets y accesorios"),
    ("Periféricos", "Teclados, ratones, monitores"),
    ("Audio", "Auriculares y altavoces"),
    ("Wearables", "Smartwatches y bandas"),
    ("Accesorios", "Fundas, cargadores, cables"),
]

MARCAS_POR_CATEGORIA = {
    "Smartphones": ["NovaTech", "Zenphone", "Lumix", "Orbex"],
    "Laptops": ["CompuMax", "AeroBook", "TitanWorks", "SwiftLine"],
    "Tablets": ["PadCore", "FlexTab", "AeroBook", "NovaTech"],
    "Periféricos": ["KeyPro", "ClickMaster", "ViewTech", "ErgoLine"],
    "Audio": ["SoundWave", "BassLine", "EchoPro", "AudioMax"],
    "Wearables": ["PulseFit", "TimeSync", "TrackOne", "VitalBand"],
    "Accesorios": ["ChargeIt", "CasePro", "LinkTech", "PowerGo"],
}
SUFIJOS_MODELO = ["Pro", "Max", "Lite", "Air", "X", "Plus", "SE", "Ultra"]


def generar_nombre_producto(nombre_categoria: str) -> str:
    marca = random.choice(MARCAS_POR_CATEGORIA[nombre_categoria])
    sufijo = random.choice(SUFIJOS_MODELO)
    numero = random.randint(10, 99)
    return f"{marca} {sufijo}{numero}"


CANALES = ["organic", "paid_ads", "social_media", "referral", "email"]
ESTADOS_PEDIDO = ["pending", "confirmed", "shipped", "delivered", "cancelled", "returned"]
PESOS_ESTADO = [0.05, 0.10, 0.15, 0.55, 0.08, 0.07]
METODOS_PAGO = ["credit_card", "paypal", "bank_transfer"]
PAISES_EU = ["España", "Francia", "Alemania", "Italia", "Portugal", "Países Bajos"]


def generar_categorias() -> pd.DataFrame:
    return pd.DataFrame(
        [{"id": i + 1, "name": n, "description": d} for i, (n, d) in enumerate(CATEGORIAS)]
    )


def generar_customers() -> pd.DataFrame:
    rows = []
    for i in range(1, N_CUSTOMERS + 1):
        rows.append(
            {
                "id": i,
                "name": fake.name(),
                "email": fake.unique.email(),
                "country": random.choice(PAISES_EU),
                "city": fake.city(),
                "acquisition_channel": random.choice(CANALES),
                "signup_date": fake.date_between(start_date="-3y", end_date="today"),
            }
        )
    return pd.DataFrame(rows)


def generar_products(categorias_df: pd.DataFrame) -> pd.DataFrame:
    categorias_dict = dict(zip(categorias_df["id"], categorias_df["name"]))
    rows = []
    for i in range(1, N_PRODUCTS + 1):
        category_id = int(random.choice(categorias_df["id"].tolist()))
        nombre_categoria = categorias_dict[category_id]
        cost = round(random.uniform(15, 800), 2)
        price = round(cost * random.uniform(1.2, 1.8), 2)
        # ~20% de productos con stock bajo (< 10), para probar la regla de reposición
        stock = random.randint(0, 9) if random.random() < 0.2 else random.randint(10, 300)
        rows.append(
            {
                "id": i,
                "category_id": category_id,
                "name": generar_nombre_producto(nombre_categoria),
                "price": price,
                "cost": cost,
                "stock": stock,
                "active": random.random() > 0.05,
            }
        )
    return pd.DataFrame(rows)


def generar_orders(customers_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for i in range(1, N_ORDERS + 1):
        status = random.choices(ESTADOS_PEDIDO, weights=PESOS_ESTADO, k=1)[0]
        order_date = fake.date_time_between(start_date="-1y", end_date="now")
        shipped_date = delivered_date = None
        if status in ("shipped", "delivered", "returned"):
            shipped_date = order_date + timedelta(days=random.randint(1, 3))
        if status in ("delivered", "returned"):
            delivered_date = (shipped_date or order_date) + timedelta(days=random.randint(2, 6))

        rows.append(
            {
                "id": i,
                "customer_id": random.randint(1, N_CUSTOMERS),
                "status": status,
                "shipping_country": random.choice(PAISES_EU),
                "shipping_city": fake.city(),
                "order_date": order_date.date(),
                "shipped_date": shipped_date.date() if shipped_date else None,
                "delivered_date": delivered_date.date() if delivered_date else None,
            }
        )
    return pd.DataFrame(rows)


def generar_order_items(orders_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    item_id = 1
    productos = products_df.to_dict("records")
    for order_id in orders_df["id"]:
        n_items = random.choices([1, 2, 3, 4], weights=[0.35, 0.35, 0.20, 0.10])[0]
        elegidos = random.sample(productos, k=min(n_items, len(productos)))
        for p in elegidos:
            rows.append(
                {
                    "id": item_id,
                    "order_id": int(order_id),
                    "product_id": p["id"],
                    "quantity": random.randint(1, 3),
                    "unit_price": p["price"],
                    "discount": random.choice([0, 0, 0, 0.05, 0.10, 0.15]),
                }
            )
            item_id += 1
    return pd.DataFrame(rows)


def generar_payments(orders_df: pd.DataFrame, order_items_df: pd.DataFrame) -> pd.DataFrame:
    totales = (
        order_items_df.assign(subtotal=lambda d: d["unit_price"] * d["quantity"] * (1 - d["discount"]))
        .groupby("order_id")["subtotal"]
        .sum()
    )
    estado_pago = {
        "pending": "pending",
        "confirmed": "pending",
        "shipped": "completed",
        "delivered": "completed",
        "cancelled": "failed",
        "returned": "refunded",
    }

    rows = []
    for i, order in enumerate(orders_df.to_dict("records"), start=1):
        rows.append(
            {
                "id": i,
                "order_id": order["id"],
                "method": random.choice(METODOS_PAGO),
                "status": estado_pago[order["status"]],
                "amount": round(float(totales.get(order["id"], 0)), 2),
                "payment_date": order["order_date"],
            }
        )
    return pd.DataFrame(rows)


def generar_reviews(orders_df: pd.DataFrame, order_items_df: pd.DataFrame) -> pd.DataFrame:
    entregados = orders_df[orders_df["status"] == "delivered"]["id"].tolist()
    items_entregados = order_items_df[order_items_df["order_id"].isin(entregados)]
    n_reviews = int(len(items_entregados) * 0.35)
    muestra = items_entregados.sample(n=n_reviews, random_state=42)

    rows = []
    for i, item in enumerate(muestra.to_dict("records"), start=1):
        rating = random.choices([1, 2, 3, 4, 5], weights=[0.03, 0.05, 0.12, 0.35, 0.45])[0]
        rows.append(
            {
                "id": i,
                "order_item_id": item["id"],
                "rating": rating,
                "comment": fake.sentence() if random.random() > 0.3 else None,
                "review_date": fake.date_between(start_date="-1y", end_date="today"),
            }
        )
    return pd.DataFrame(rows)


def cargar_dataframe(client: bigquery.Client, df: pd.DataFrame, nombre_tabla: str) -> None:
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{nombre_tabla}"
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    job = client.load_table_from_dataframe(df, table_ref, job_config=job_config)
    job.result()
    print(f"Cargados {len(df)} registros en {nombre_tabla}")


def ejecutar_generacion() -> None:
    client = obtener_cliente()

    categorias_df = generar_categorias()
    customers_df = generar_customers()
    products_df = generar_products(categorias_df)
    orders_df = generar_orders(customers_df)
    order_items_df = generar_order_items(orders_df, products_df)
    payments_df = generar_payments(orders_df, order_items_df)
    reviews_df = generar_reviews(orders_df, order_items_df)

    cargar_dataframe(client, categorias_df, "categories")
    cargar_dataframe(client, customers_df, "customers")
    cargar_dataframe(client, products_df, "products")
    cargar_dataframe(client, orders_df, "orders")
    cargar_dataframe(client, order_items_df, "order_items")
    cargar_dataframe(client, payments_df, "payments")
    cargar_dataframe(client, reviews_df, "reviews")

    print(
        f"\nTotal: {len(customers_df)} clientes, {len(products_df)} productos, "
        f"{len(orders_df)} pedidos, {len(order_items_df)} líneas, "
        f"{len(payments_df)} pagos, {len(reviews_df)} valoraciones."
    )


if __name__ == "__main__":
    ejecutar_generacion()