"""Cliente autenticado de BigQuery, reutilizable en todos los scripts."""

from google.cloud import bigquery
from google.oauth2 import service_account

from bq_config import PROJECT_ID, CREDENTIALS_PATH


def obtener_cliente() -> bigquery.Client:
    credentials = service_account.Credentials.from_service_account_file(CREDENTIALS_PATH)
    return bigquery.Client(project=PROJECT_ID, credentials=credentials)