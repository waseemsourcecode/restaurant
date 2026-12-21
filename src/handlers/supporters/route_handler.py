from handlers.auth.login_user import login_user 
from handlers.auth.get_user import get_user
from handlers.auth.register_user import register_user
from handlers.inventory.stocks import update_stock
from handlers.inventory.menus import get_menu
from handlers.inventory.orders import cancel_order, create_order, get_orders
from handlers.media.images import get_image, upload_image, upload_image


def route_request(method, path, event):
    routes = {
        # AUTH ROUTING
         ("POST", "/login"): lambda: login_user(event.get("body")),
        ("POST", "/register"): lambda: register_user(event.get("body")),
            # PROFILE ROUTING
        ("GET", "/users"): lambda: get_user(event.get("queryStringParameters")),
        # INVENTORY ROUTING
        ("GET", "/menu"): lambda: get_menu(),
        ("PUT", "/menu/stock"): lambda: update_stock(event.get("body")),
        ("POST", "/upload-image"): lambda: upload_image(event.get("body"), event.get("headers")),
        ("GET", "/get-image"): lambda: get_image(event.get("queryStringParameters")),
        # ORDER ROUTING
        ("POST", "/orders"): lambda: create_order(event.get("body"), event.get("headers")),
        ("GET", "/orders"): lambda: get_orders(event.get("headers")),
        ("POST", "/orders/cancel"): lambda: cancel_order(event.get("body"), event.get("headers")),
    }

    return routes.get((method, path))