import os
from dotenv import load_dotenv
import psycopg
from psycopg.rows import dict_row

# REMOTE (Neon) DATABASE CONNECTION
load_dotenv()

def get_connection():
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is not set")
    return psycopg.connect(database_url, row_factory=dict_row)

# LOCAL
# def get_connection():
#     return psycopg.connect(
#         host=os.environ.get("DB_HOST", "localhost"),
#         port=os.environ.get("DB_PORT", "5433"),
#         dbname=os.environ.get("DB_NAME", "restaurant_db"),
#         user=os.environ.get("DB_USER", "postgres"),
#         password=os.environ.get("DB_PASSWORD", "1234567"),  # Use your actual Postgres password
#         row_factory=dict_row,  # Returns each row as a Python dict (e.g., {"id": 1, "name": ...})
#     )