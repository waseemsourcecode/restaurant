import json
from db import get_connection

def get_menu():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, price, quantity FROM menu_items ORDER BY id;")
            items = cur.fetchall()

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"menu": items}, default=float),
    }