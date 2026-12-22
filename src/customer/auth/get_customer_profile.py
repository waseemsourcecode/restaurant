import json
from db import get_connection
from customer.auth.password_utility import verify_auth_token
from customer.handlers.db_schemas import db_schema


def get_customer_profile(headers=None):
    # 1. Require valid JWT token in headers
    payload, auth_error = verify_auth_token(headers)
    if auth_error:
        return auth_error

    user_id = payload.get("user_id")
    if not user_id:
        return {
            "statusCode": 401,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid token: missing user_id"}),
        }

    # 2. Fetch profile strictly for the authenticated user
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT id, user_name, phone_number, email, landmark, latitude, longitude, pin_code, user_role, created_at
                FROM {db_schema.tables.CUSTOMERS}
                WHERE id = %s;
                """,
                (user_id,),
            )
            user = cur.fetchone()

    if not user:
        return {
            "statusCode": 404,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Customer profile not found"}),
        }

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(
            {
                "user": {
                    "id": user["id"],
                    "user_name": user["user_name"],
                    "phone_number": user["phone_number"],
                    "email": user["email"],
                    "landmark": user["landmark"],
                    "loc": {"lat": user["latitude"], "lng": user["longitude"]},
                    "pin_code": user["pin_code"],
                    "user_role": user["user_role"],
                    "created_at": str(user["created_at"]),
                }
            }
        ),
    }