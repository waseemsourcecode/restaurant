import json
from handlers.auth.login_user import login_user 
from handlers.auth.get_user import get_user
from handlers.auth.register_user import register_user
from handlers.inventory.stocks import update_stock
from handlers.inventory.menus import get_menu
from handlers.inventory.orders import create_order
from handlers.media.images import get_image, upload_image, upload_image


def lambda_handler(event,context):
    # Extract the HTTP method and path from the event
    method = event.get("httpMethod","")
    path = event.get("path","")
    # Route the request based on the method and path
    if method == "GET" and path == "/menu":
        return get_menu()
    elif method == "POST" and path == "/orders":
        return create_order(event.get("body"), event.get("headers"))
    elif  method == "PUT" and path == "/menu/stock":
        return update_stock(event.get("body"))
    elif method == "POST" and path == "/upload-image":
        return upload_image(event.get("body"), event.get("headers"))

    elif method == "GET" and path == "/get-image":
        return get_image(event.get("queryStringParameters"))
    elif method == "POST" and path == "/register":
        return register_user(event.get("body"))
    elif method == "GET" and path == "/users":
        return get_user(event.get("queryStringParameters"))
    elif method == "POST" and path == "/login":
        return login_user(event.get("body"))
    else:
        return {
            "statusCode": 404,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Not Found"})
        }