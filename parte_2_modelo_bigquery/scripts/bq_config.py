"""Configuración compartida — Parte II TC_03_SQL (BigQuery).

Nota de nombre: se llama `bq_config.py` (no `config.py`) a propósito, para
evitar choques cuando otro módulo (ej. `bonus_rag_agente/config.py`) se
importa en el mismo proceso — dos archivos llamados `config.py` en carpetas
distintas colisionan en `sys.modules` si ambas carpetas están en sys.path.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(override=True)

# scripts/ -> parte_2_modelo_bigquery/ -> IA_RAG_SQL (raíz del repo)
ROOT_DIR = Path(__file__).resolve().parents[2]

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("BQ_DATASET_ID")

_creds_raw = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "")
CREDENTIALS_PATH = str((ROOT_DIR / _creds_raw).resolve()) if _creds_raw else None

BQ_LOCATION = "EU"
