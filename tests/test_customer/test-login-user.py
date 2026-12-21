import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from app import lambda_handler

event = {
    "httpMethod": "POST",
    "path": "/login",
    "body": json.dumps({
        "email": "waseem@example.com",
        "password": "1234567",
    }),
}

print("--- Testing POST /login ---")
res = lambda_handler(event, None)
print("Response:", res)
# for attempt in range(1, 7):
#     print(f"\n--- Attempt {attempt} ---")
#     res = lambda_handler(event, None)
#     print("Response:", res)