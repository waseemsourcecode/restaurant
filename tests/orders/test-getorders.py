import sys
import os 

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from app import lambda_handler

# Test 1: Fetch orders from PostgreSQL
print("--- Testing GET /orders ---")
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiZDYxOWU2YTctNjc4YS00Yjg0LThmMTQtMWE3OTZiMDEwNzYzIiwiaWF0IjoxNzk3ODIyNDUyLCJleHAiOjE3OTc4MjYwNTJ9.v0cjEmFFhe0XDyn9Ri89GYY9fOko3Xew7Xwunals-jk"
orders_res = lambda_handler({"httpMethod": "GET", "path": "/orders","headers": {
        "Authorization": f"Bearer {AUTH_TOKEN}",
        "Content-Type": "application/json",
    }}, AUTH_TOKEN)

 
print("Response:", orders_res)
 