import json
from db import get_connection

def update_stock(raw_body):
    try:
        data = json.loads(raw_body or "{}")
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON format"}),
        }

    items = data.get("items")
    if not items or not isinstance(items, list):
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Missing required field: items"}),
        }

    updated_items = []

    with get_connection() as conn:
        with conn.cursor() as cur:
            for item in items:
                name = item.get("name")
                qty = item.get("quantity")

                if not name or not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
                    return {
                        "statusCode": 400,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": "Each item needs a valid 'name' and a positive integer 'quantity'"
                        }),
                    }

                # Add stock and return the new row
                cur.execute(
                    """
                    UPDATE menu_items
                    SET quantity = quantity + %s
                    WHERE name = %s
                    RETURNING id, name, quantity;
                    """,
                    (qty, name),
                )
                row = cur.fetchone()

                if not row:
                    return {
                        "statusCode": 404,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": f"Menu item not found: {name}"}),
                    }

                updated_items.append(row)

        conn.commit()

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "message": "Stock updated successfully",
            "updated": updated_items,
        }),
    }