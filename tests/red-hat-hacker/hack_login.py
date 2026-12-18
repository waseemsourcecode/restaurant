import sys
import os
import json
import jwt

# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from app import lambda_handler

def try_login(label, payload):
    print(f"\n--- {label} ---")
    res = lambda_handler(
        {
            "httpMethod": "POST",
            "path": "/login",
            "body": payload if isinstance(payload, str) else json.dumps(payload),
        },
        None,
    )
    print(res)

# 1. Classic SQL Injection in email
try_login(
    "Attack 1: SQL Injection (' OR '1'='1)",
    {"email": "' OR '1'='1' --", "password": "anything"},
)

# 2. SQL Injection with known-style comment
try_login(
    "Attack 2: SQL Injection (UNION / Comment)",
    {"email": "admin@example.com' --", "password": "wrong"},
)

# 3. Empty / whitespace bypass
try_login(
    "Attack 3: Empty strings",
    {"email": "", "password": ""},
)

# 4. Type confusion (sending list/dict/int instead of string)
try_login(
    "Attack 4: Type confusion (non-string values)",
    {"email": ["a@b.com"], "password": {"$ne": ""}},
)

# 5. Malformed JSON
try_login(
    "Attack 5: Broken JSON",
    "{email: broken",
)

# 6. Brute-force simulation (50 rapid guesses)
print("\n--- Attack 6: Rapid Brute Force (20 attempts) ---")
statuses = []
for i in range(20):
    res = lambda_handler(
        {
            "httpMethod": "POST",
            "path": "/login",
            "body": json.dumps({"email": "aarav@example.com", "password": f"guess{i}"}),
        },
        None,
    )
    statuses.append(res["statusCode"])
print("Statuses returned:", statuses)

# 7. JWT Forgery test (using the default fallback secret!)
print("\n--- Attack 7: Forging a JWT with default secret ---")
fake_token = jwt.encode(
    {"user_id": "504564c0-3d95-4ab3-a32f-f4f8e47851a7"},
    "change-this-secret-in-production",
    algorithm="HS256",
)
print("Forged token created:", fake_token[:60] + "...")