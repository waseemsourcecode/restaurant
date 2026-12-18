import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from app import lambda_handler

# Test 1: Fetch menu from PostgreSQL
print("--- Testing GET /menu ---")
menu_res = lambda_handler({"httpMethod": "GET", "path": "/menu"}, None)
print("Response:", menu_res)
 