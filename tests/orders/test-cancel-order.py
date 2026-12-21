import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from app import lambda_handler

# Paste a fresh, non-expired token returned by POST /login
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiZDYxOWU2YTctNjc4YS00Yjg0LThmMTQtMWE3OTZiMDEwNzYzIiwiaWF0IjoxNzk3ODIyNDUyLCJleHAiOjE3OTc4MjYwNTJ9.v0cjEmFFhe0XDyn9Ri89GYY9fOko3Xew7Xwunals-jk"

# Paste an existing order_id from your Neon `orders` table (e.g., from create_order)
ORDER_ID = "74a4a683"

print("--- 1. Testing POST /orders/cancel (Valid Cancel) ---")
cancel_event = {
    "httpMethod": "POST",
    "path": "/orders/cancel",
    "headers": {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json",
    },
    "body": json.dumps({"order_id": ORDER_ID}),
}
cancel_res = lambda_handler(cancel_event, None)
print("Response:", cancel_res)

print("\n--- 2. Testing POST /orders/cancel (Already Cancelled -> expects 409) ---")
repeat_res = lambda_handler(cancel_event, None)
print("Response:", repeat_res)

print("\n--- 3. Testing POST /orders/cancel (No Auth Header -> expects 401) ---")
no_auth_event = {
    "httpMethod": "POST",
    "path": "/orders/cancel",
    "body": json.dumps({"order_id": ORDER_ID}),
}
no_auth_res = lambda_handler(no_auth_event, None)
print("Response:", no_auth_res)