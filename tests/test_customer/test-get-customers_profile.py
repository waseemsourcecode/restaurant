import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from app import lambda_handler

print("--- Testing GET /users ---")
res_by_id = lambda_handler(
    {
        "httpMethod": "GET",
        "path": "/customer/profile",
    },
    None,
)
print("Response:", res_by_id)

print("--- Testing GET /users?id=1 ---")
res_by_id = lambda_handler(
    {
        "httpMethod": "GET",
        "path": "/customer/profile",
        "queryStringParameters": {"id": "1"},
    },
    None,
)
print("Response:", res_by_id)

print("\n--- Testing GET /customer_profile?email=aarav@example.com ---")
res_by_email = lambda_handler(
    {
        "httpMethod": "GET",
        "path": "/customer/profile",
        "queryStringParameters": {"email": "aarav@example.com"},
    },
    None,
)
print("Response:", res_by_email)