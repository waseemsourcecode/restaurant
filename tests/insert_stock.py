import json
import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))
from app import lambda_handler


print("\n--- Testing PUT /menu/stock ---")
stock_event = {
    "httpMethod": "PUT",
    "path": "/menu/stock",
    "body": json.dumps({
        "items": [
            {"name": "Margherita Pizza", "quantity": 5},
            {"name": "Pepperoni Pizza", "quantity": 3},
        ]
    }),
}
stock_res = lambda_handler(stock_event, None)
print("Response:", stock_res)