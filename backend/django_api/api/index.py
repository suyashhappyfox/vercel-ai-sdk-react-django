"""
Vercel serverless function handler for Django API.
This file serves as the entry point for Vercel serverless functions.
"""

import json
import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

# Set Django settings module
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "django_api.settings")

# Import Django (must be after path/settings configuration)
import django  # noqa: E402

django.setup()

# Import Django views directly (must be after django.setup())
from django_api.api.views import handle_chat_data  # noqa: E402


def handler(request):
    """
    Vercel serverless function handler.
    Routes requests to Django views.
    """
    try:
        # Extract request data
        method = request.get("method", "GET")
        path = request.get("path", "/")
        headers = request.get("headers", {})
        body = request.get("body", b"")
        query_params = request.get("queryStringParameters", {}) or {}

        # Parse body if it's JSON
        try:
            if body:
                body_data = (
                    json.loads(body)
                    if isinstance(body, str)
                    else json.loads(body.decode("utf-8"))
                )
            else:
                body_data = {}
        except Exception:
            body_data = {}

        # Create a mock Django request object
        from django.test import RequestFactory

        factory = RequestFactory()

        # Create Django request
        if method == "POST":
            django_request = factory.post(
                path,
                data=body_data,
                content_type=headers.get("content-type", "application/json"),
            )
        else:
            django_request = factory.get(path, data=query_params)

        # Set headers
        for key, value in headers.items():
            django_request.META[f"HTTP_{key.upper().replace('-', '_')}"] = value

        # Route to the chat endpoint
        if path.startswith("/api/chat") or path == "/api/chat":
            # Call the view function directly
            response = handle_chat_data(django_request)

            # Handle StreamingHttpResponse
            if hasattr(response, "streaming_content"):
                # For streaming responses, we need to return the generator
                # Vercel serverless functions can handle streaming
                return {
                    "statusCode": response.status_code,
                    "headers": dict(response.items()),
                    "body": response.streaming_content,
                }
            else:
                # Regular response
                return {
                    "statusCode": response.status_code,
                    "headers": dict(response.items()),
                    "body": response.content.decode("utf-8")
                    if isinstance(response.content, bytes)
                    else str(response.content),
                }
        else:
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Not found"}),
            }

    except Exception as e:
        import traceback

        traceback.print_exc()
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)}),
        }
