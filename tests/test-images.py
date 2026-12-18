import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from app import lambda_handler

# Paste a fresh token from POST /login
AUTH_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiZDYxOWU2YTctNjc4YS00Yjg0LThmMTQtMWE3OTZiMDEwNzYzIiwiaWF0IjoxNzk3NjA3MTQ3LCJleHAiOjE3OTc2MTA3NDd9.wiKTaDiSlXYVtYbhjdYQg7RhxScTGSYUOdc_Q_19BHU"

# Tiny valid 1x1 PNG encoded in base64
SAMPLE_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)

print("--- Testing POST /upload-image ---")
upload_res = lambda_handler(
    {
        "httpMethod": "POST",
        "path": "/upload-image",
        "headers": {"Authorization": f"Bearer {AUTH_TOKEN}"},
        "body": json.dumps({
            "file_name": "margherita.png",
            "content_type": "image/png",
            "image_base64": SAMPLE_PNG_BASE64,
        }),
    },
    None,
)
print("Upload response:", upload_res)

if upload_res["statusCode"] == 201:
    image_id = json.loads(upload_res["body"])["image_id"]

    print("\n--- Testing GET /get-image ---")
    get_res = lambda_handler(
        {
            "httpMethod": "GET",
            "path": "/get-image",
            "queryStringParameters": {"id": image_id},
        },
        None,
    )
    print("Get status:", get_res["statusCode"])
    print("Content-Type:", get_res["headers"]["Content-Type"])
    print("isBase64Encoded:", get_res.get("isBase64Encoded"))
    print("Body preview:", get_res["body"][:40] + "...")