import json
from db import get_connection
from handlers.supporters.db_handler import db_handler

def get_menu():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT id, name, price, quantity FROM {db_handler.tables.MENU_ITEMS} ORDER BY id;")
            items = cur.fetchall()

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"menu": items}, default=float),
    }