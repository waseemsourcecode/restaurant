import json
import uuid
from db import get_connection
from customer.handlers.db_schemas import db_schema
from customer.auth.password_utility import verify_auth_token

def update_order_status_by_admin(raw_body,headers=None):
    payload,auth_error = verify_auth_token(headers)
    if auth_error:
        return auth_error
    


def cancel_order(raw_body, headers=None):
    # 1. Verify JWT token
    payload, auth_error = verify_auth_token(headers)
    if auth_error:
        return auth_error

    user_id = payload.get("user_id")

    # 2. Parse and validate request body
    try:
        data = json.loads(raw_body or "{}")
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON format"}),
        }

    order_id = (data.get("order_id") or "").strip()
    if not order_id:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Missing required field: order_id"}),
        }

    with get_connection() as conn:
        with conn.cursor() as cur:
            # 3. Lock the order row and check its current status
            cur.execute(
                f"SELECT order_id, status FROM {db_schema.tables.ORDERS} WHERE order_id = %s FOR UPDATE;",
                (order_id,),
            )
            order = cur.fetchone()

            if not order:
                return {
                    "statusCode": 404,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": f"Order not found: {order_id}"}),
                }

            current_status = (order["status"] or "").lower()

            if current_status == db_schema.order_statuses.CANCELLED:
                return {
                    "statusCode": 409,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Order is already cancelled"}),
                }

            if current_status == db_schema.order_statuses.COMPLETED:
                return {
                    "statusCode": 409,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Completed orders cannot be cancelled"}),
                }

            # 4. Update order status to cancelled
            cur.execute(
                f"UPDATE {db_schema.tables.ORDERS} SET status = %s WHERE order_id = %s;",
                (db_schema.order_statuses.CANCELLED, order_id),
            )

        conn.commit()

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "message": "Order cancelled successfully",
            "order_id": order_id,
            "user_id": user_id,
            "status": db_schema.order_statuses.CANCELLED,
        }),
    }


def get_orders(headers=None):
    # 0. Verify JWT before anything else
    payload, auth_error = verify_auth_token(headers)
    if auth_error:
        return auth_error

    user_id = payload.get("user_id")  # Authenticated user from the token

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT order_id, status FROM {db_schema.tables.ORDERS} WHERE user_id = %s ORDER BY created_at DESC;",
                (user_id,),
            )
            orders = cur.fetchall()

            for order in orders:
                cur.execute(
                    f"SELECT item_name, quantity FROM {db_schema.tables.ORDER_ITEMS} WHERE order_id = %s;",
                    (order["order_id"],),
                )
                order["items"] = cur.fetchall()

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"orders": orders}),
    }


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
            # 1. Check availability for every item BEFORE creating the order
            for item in items:
                cur.execute(
                    f"SELECT is_available FROM {db_schema.tables.MENU_ITEMS} WHERE name = %s;",
                    (item["name"],),
                )
                row = cur.fetchone()

                if not row:
                    return {
                        "statusCode": 404,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({"error": f"Menu item not found: {item['name']}"}),
                    }

                if not row["is_available"]:
                    return {
                        "statusCode": 409,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Menu item is currently unavailable: {item['name']}"
                        }),
                    }

            # 2. Insert the main order
            cur.execute(
                f"INSERT INTO {db_schema.tables.ORDERS} (user_id, order_id, status) VALUES (%s, %s, %s);",
                (user_id, order_id, db_schema.order_statuses.RECEIVED),
            )

            # 3. Insert order items (no stock deduction needed for made-to-order items)
            for item in items:
                cur.execute(
                    f"INSERT INTO {db_schema.tables.ORDER_ITEMS} (order_id, item_name, quantity) VALUES (%s, %s, %s);",
                    (order_id, item["name"], item["quantity"]),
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
            "status": db_schema.order_statuses.RECEIVED,
        }),
    }