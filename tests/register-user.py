import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from app import lambda_handler

event = {
    "httpMethod": "POST",
    "path": "/register",
    "body": json.dumps({
        "user_name": "Waseem",
        "password":"1234567",
        "phone_number": "9797665654",
        "email": "waseem@example.com",
        "landmark": "Near City Mall",
        "loc": {"lat": 32.7266, "lng": 74.8570},
        "pin_code": "180001",
    }),
}

print("--- Testing POST /register ---")
res = lambda_handler(event, None)
print("Response:", res)