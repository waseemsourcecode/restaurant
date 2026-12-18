import json
import uuid
from db import get_connection
from handlers.auth.password import verify_auth_token

def create_order(raw_body, headers=None):
    # 0. Verify JWT before anything else
    payload, auth_error = verify_auth_token(headers)
    if auth_error:
        return auth_error

    user_id = payload.get("user_id")  # Authenticated user from the token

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

    for item in items:
        if not isinstance(item, dict) or not item.get("name"):
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Each item must have a valid 'name'"}),
            }

        qty = item.get("quantity")
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": f"Invalid quantity for {item['name']}: must be a positive integer"}),
            }

    order_id = str(uuid.uuid4())[:8]

    with get_connection() as conn:
        with conn.cursor() as cur:
            # 1. Check stock for every item BEFORE creating the order
            for item in items:
                cur.execute(
                    "SELECT quantity FROM menu_items WHERE name = %s FOR UPDATE;",
                    (item["name"],),
                )
                row = cur.fetchone()

                if not row:
                    return {
                        "statusCode": 404,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": f"Menu item not found: {item['name']}"}),
                    }

                available_qty = row["quantity"]
                if available_qty < item["quantity"]:
                    return {
                        "statusCode": 409,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Insufficient stock for {item['name']}. Available: {available_qty}, requested: {item['quantity']}"
                        }),
                    }

            # 2. Insert the main order
            cur.execute(
                "INSERT INTO orders (order_id, status) VALUES (%s, %s);",
                (order_id, "RECEIVED"),
            )

            # 3. Insert order items and subtract from menu_items stock
            for item in items:
                cur.execute(
                    "INSERT INTO order_items (order_id, item_name, quantity) VALUES (%s, %s, %s);",
                    (order_id, item["name"], item["quantity"]),
                )
                cur.execute(
                    "UPDATE menu_items SET quantity = quantity - %s WHERE name = %s;",
                    (item["quantity"], item["name"]),
                )

        conn.commit()

    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "message": "Order placed successfully",
            "order_id": order_id,
            "user_id": user_id,
            "items": items,
            "status": "RECEIVED",
        }),
    }