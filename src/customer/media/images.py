import base64
import json
import uuid
from db import get_connection
from customer.auth.password_utility import verify_auth_token

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}
MAX_IMAGE_BYTES = 2 * 1024 * 1024  # 2 MB limit

def upload_image(raw_body, headers=None):
    # 1. Require valid JWT token to upload images
    _, auth_error = verify_auth_token(headers)
    if auth_error:
        return auth_error

    try:
        data = json.loads(raw_body or "{}")
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON format"}),
        }

    file_name = (data.get("file_name") or "").strip()
    content_type = (data.get("content_type") or "").strip().lower()
    image_base64 = (data.get("image_base64") or "").strip()

    if not file_name or not content_type or not image_base64:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Required fields: file_name, content_type, image_base64"}),
        }

    if content_type not in ALLOWED_CONTENT_TYPES:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Unsupported content_type. Allowed: {', '.join(sorted(ALLOWED_CONTENT_TYPES))}"}),
        }

    # Strip data URL prefix if client sends "data:image/png;base64,...."
    if "," in image_base64 and image_base64.startswith("data:"):
        image_base64 = image_base64.split(",", 1)[1]

    # Validate base64 and check decoded byte size
    try:
        decoded_bytes = base64.b64decode(image_base64, validate=True)
    except Exception:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid base64 image data"}),
        }

    if len(decoded_bytes) > MAX_IMAGE_BYTES:
        return {
            "statusCode": 413,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Image too large. Maximum size is 2 MB"}),
        }

    image_id = str(uuid.uuid4())[:12]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO menu_images (id, file_name, content_type, image_data)
                VALUES (%s, %s, %s, %s);
                """,
                (image_id, file_name, content_type, image_base64),
            )
        conn.commit()

    image_url = f"/get-image?id={image_id}"

    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "message": "Image uploaded successfully",
            "image_id": image_id,
            "image_url": image_url,
            "content_type": content_type,
            "size_bytes": len(decoded_bytes),
        }),
    }


def get_image(query_params):
    params = query_params or {}
    image_id = (params.get("id") or "").strip()

    with get_connection() as conn:
        with conn.cursor() as cur:
            # Case 1: No id provided -> return all images with their image_url
            if not image_id:
                cur.execute(
                    """
                    SELECT id, file_name, content_type, created_at
                    FROM menu_images
                    ORDER BY created_at DESC;
                    """
                )
                rows = cur.fetchall()

                images = [
                    {
                        "image_id": r["id"],
                        "file_name": r["file_name"],
                        "content_type": r["content_type"],
                        "image_url": f"/get-image?id={r['id']}",
                        "created_at": str(r["created_at"]),
                    }
                    for r in rows
                ]

                return {
                    "statusCode": 200,
                    "headers": {"Content-Type": "application/json"},
                    "body": json.dumps({"images": images}),
                }

            # Case 2: id provided -> return that specific image
            cur.execute(
                """
                SELECT file_name, content_type, image_data
                FROM menu_images
                WHERE id = %s;
                """,
                (image_id,),
            )
            row = cur.fetchone()

    if not row:
        return {
            "statusCode": 404,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Image not found"}),
        }

    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": row["content_type"],
            "Cache-Control": "public, max-age=86400",
        },
        "isBase64Encoded": True,
        "body": row["image_data"],
    }

# def get_image(query_params):
#     params = query_params or {}
#     image_id = (params.get("id") or "").strip()

#     if not image_id:
#         return {
#             "statusCode": 400,
#             "headers": {"Content-Type": "application/json"},
#             "body": json.dumps({"error": "Missing required query parameter: id"}),
#         }

#     with get_connection() as conn:
#         with conn.cursor() as cur:
#             cur.execute(
#                 """
#                 SELECT file_name, content_type, image_data
#                 FROM menu_images
#                 WHERE id = %s;
#                 """,
#                 (image_id,),
#             )
#             row = cur.fetchone()

#     if not row:
#         return {
#             "statusCode": 404,
#             "headers": {"Content-Type": "application/json"},
#             "body": json.dumps({"error": "Image not found"}),
#         }

#     return {
#         "statusCode": 200,
#         "headers": {
#             "Content-Type": row["content_type"],
#             "Cache-Control": "public, max-age=86400",
#         },
#         "isBase64Encoded": True,
#         "body": row["image_data"],
#     }