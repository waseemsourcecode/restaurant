import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from app import lambda_handler

# Paste a valid, non-expired token returned by POST /login
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiNTA0NTY0YzAtM2Q5NS00YWIzLWEzMmYtZjRmOGU0Nzg1MWE3IiwiaWF0IjoxNzk3NTk5NDk0LCJleHAiOjE3OTc2MDMwOTR9.Q5lYK_R62JnW7-cQ2UCOYp_5_gw4Jza0dBBkKBl3YsA"

print("\n--- Testing POST /orders ---")
order_event = {
    "httpMethod": "POST",
    "path": "/orders",
    "headers": {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json",
    },
    "body": json.dumps({"items": [{"name": "Margherita Pizza", "quantity": 2}]}),
}
order_res = lambda_handler(order_event, None)
print("Response:", order_res)