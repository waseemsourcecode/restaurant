import json 
from handlers.supporters.route_handler import route_request


def lambda_handler(event, context):
    method = event.get("httpMethod", "")
    path = event.get("path", "")

    # Get the correct handler function
    handler = route_request(method, path, event)

    if handler:
        return handler()

    return {
        "statusCode": 404,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"error": "Not Found"})
    }
