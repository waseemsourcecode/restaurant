import json
import psycopg
from db import get_connection
from customer.auth.password_utility import hash_password
from customer.handlers.db_schemas import db_schema


def register_user(raw_body):
    try:
        data = json.loads(raw_body or "{}")
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON format"}),
        }

    user_name = (data.get("user_name") or "").strip()
    phone_number = (data.get("phone_number") or "").strip()
    email = (data.get("email") or "").strip().lower()
    landmark = (data.get("landmark") or "").strip()
    pin_code = str(data.get("pin_code") or "").strip()
    loc = data.get("loc")

    # 1. Check required fields
    missing = []
    if not user_name:
        missing.append("user_name")
    if not phone_number:
        missing.append("phone_number")
    if not email:
        missing.append("email")
    password = data.get("password") or ""
    if not password or len(password) < 6:
        missing.append("password (min 6 chars)")
    if not landmark:
        missing.append("landmark")
    if not pin_code:
        missing.append("pin_code")
    if not isinstance(loc, dict) or loc.get("lat") is None or loc.get("lng") is None:
        missing.append("loc (with lat and lng)")

    if missing:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Missing required fields: {', '.join(missing)}"}),
        }

    # 2. Validate lat/lng are valid numbers
    try:
        lat = float(loc["lat"])
        lng = float(loc["lng"])
    except (TypeError, ValueError):
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "loc.lat and loc.lng must be valid numbers"}),
        }

    # 3. Insert customer into PostgreSQL
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                password_hash = hash_password(password)

                cur.execute(
                    f"""
                    INSERT INTO {db_schema.tables.CUSTOMERS}
                        (user_name, phone_number, email, landmark, latitude, longitude, pin_code, password_hash, user_role)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, user_name, phone_number, email, landmark, latitude, longitude, pin_code, user_role;
                    """,
                    (
                        user_name,
                        phone_number,
                        email,
                        landmark,
                        lat,
                        lng,
                        pin_code,
                        password_hash,
                        db_schema.roles.CUSTOMERS,
                    ),
                )
                user = cur.fetchone()
            conn.commit()
    except psycopg.errors.UniqueViolation:
        return {
            "statusCode": 409,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "A customer with this phone number or email already exists"}),
        }

    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "message": "Customer registered successfully",
            "user": {
                "id": user["id"],
                "user_name": user["user_name"],
                "phone_number": user["phone_number"],
                "email": user["email"],
                "landmark": user["landmark"],
                "loc": {"lat": user["latitude"], "lng": user["longitude"]},
                "pin_code": user["pin_code"],
                "user_role": user["user_role"],
            },
        }),
    }