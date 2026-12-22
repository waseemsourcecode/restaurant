from datetime import datetime, timedelta, timezone
import json
from customer.auth.password_utility import verify_password, create_auth_token
from db import get_connection
from customer.handlers.db_schemas import db_schema

MAX_FAILED_ATTEMPTS = 5
LOCK_MINUTES = 15


def login_user(raw_body):
    try:
        data = json.loads(raw_body or "{}")
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON format"}),
        }

    if not isinstance(data, dict):
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "JSON body must be an object"}),
        }

    raw_email = data.get("email")
    raw_password = data.get("password")

    if not isinstance(raw_email, str) or not isinstance(raw_password, str):
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Email and password must be strings"}),
        }

    email = raw_email.strip().lower()
    password = raw_password

    if not email or not password:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Email and password are required"}),
        }

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT id, email, password_hash, failed_attempts, locked_until
                FROM {db_schema.tables.CUSTOMERS}
                WHERE email = %s;
                """,
                (email,),
            )
            user = cur.fetchone()

            if not user:
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Invalid email or password"}),
                }

            now = datetime.now(timezone.utc)
            locked_until = user["locked_until"]
            if locked_until and locked_until.tzinfo is None:
                locked_until = locked_until.replace(tzinfo=timezone.utc)

            # 1. Check if account is currently locked
            if locked_until and locked_until > now:
                return {
                    "statusCode": 429,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({
                        "error": "Too many failed login attempts. Try again later.",
                        "locked_until": locked_until.isoformat(),
                    }),
                }

            # 2. Wrong password -> increment counter (and lock on 5th failure)
            if not verify_password(password, user["password_hash"]):
                new_attempts = (user["failed_attempts"] or 0) + 1
                if new_attempts >= MAX_FAILED_ATTEMPTS:
                    lock_time = now + timedelta(minutes=LOCK_MINUTES)
                    cur.execute(
                        f"""
                        UPDATE {db_schema.tables.CUSTOMERS}
                        SET failed_attempts = %s, locked_until = %s
                        WHERE id = %s;
                        """,
                        (new_attempts, lock_time, user["id"]),
                    )
                    conn.commit()
                    return {
                        "statusCode": 429,
                        "headers": {"Content-Type": "application/json"},
                        "body": json.dumps({
                            "error": f"Account locked for {LOCK_MINUTES} minutes due to too many failed attempts.",
                            "locked_until": lock_time.isoformat(),
                        }),
                    }

                cur.execute(
                    f"UPDATE {db_schema.tables.CUSTOMERS} SET failed_attempts = %s WHERE id = %s;",
                    (new_attempts, user["id"]),
                )
                conn.commit()
                return {
                    "statusCode": 401,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"error": "Invalid email or password"}),
                }

            # 3. Correct password -> reset failed_attempts and lock
            cur.execute(
                f"UPDATE {db_schema.tables.CUSTOMERS} SET failed_attempts = 0, locked_until = NULL WHERE id = %s;",
                (user["id"],),
            )
        conn.commit()

    token, expires_at = create_auth_token(user["id"])

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "message": "Login successful",
            "user_id": user["id"],
            "auth_token": token,
            "expires_at": expires_at,
        }),
    }