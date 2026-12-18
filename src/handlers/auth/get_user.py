import json
from db import get_connection

def get_user(query_params):
    params = query_params or {}
    user_id = params.get("id")
    email = (params.get("email") or "").strip().lower()

    if not user_id and not email:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Provide either 'id' or 'email' query parameter"}),
        }

    with get_connection() as conn:
        with conn.cursor() as cur:
            if user_id:
                cur.execute(
                    """
                    SELECT id, user_name, phone_number, email, landmark, latitude, longitude, pin_code, created_at
                    FROM users
                    WHERE id = %s;
                    """,
                    (str(user_id).strip(),),
                )
            else:
                cur.execute(
                    """
                    SELECT id, user_name, phone_number, email, landmark, latitude, longitude, pin_code, created_at
                    FROM users
                    WHERE email = %s;
                    """,
                    (email,),
                )

            user = cur.fetchone()

    if not user:
        return {
            "statusCode": 404,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "User not found"}),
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
                    "created_at": str(user["created_at"]),
                }
            }
        ),
    }