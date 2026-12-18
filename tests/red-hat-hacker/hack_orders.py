import sys
import os
import json
import jwt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from app import lambda_handler

order_body = json.dumps({"items": [{"name": "Paneer Tikka", "quantity": 1}]})

def try_order(label, headers=None):
    print(f"\n--- {label} ---")
    res = lambda_handler(
        {
            "httpMethod": "POST",
            "path": "/orders",
            "headers": headers or {},
            "body": order_body,
        },
        None,
    )
    print(res)

# 1. No token at all
try_order("Attack 1: No Authorization header")

# 2. Forged token signed with wrong secret
fake_token = jwt.encode(
    {"user_id": "504564c0-3d95-4ab3-a32f-f4f8e47851a7"},
    "wrong-hacker-secret",
    algorithm="HS256",
)
try_order("Attack 2: Forged token (wrong secret)", {"Authorization": f"Bearer {fake_token}"})

# 3. Garbage token string
try_order("Attack 3: Garbage token", {"Authorization": "Bearer abc.def.ghi"})