import os
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.middleware.csrf import get_token
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from dotenv import load_dotenv
from openai import OpenAI
from vercel import oidc

from .serializers import ChatRequestSerializer
from .utils.prompt import (
    convert_to_openai_messages,
    ClientMessage,
    ClientMessagePart,
    ClientAttachment,
    ToolInvocation,
)
from .utils.stream import stream_text
from .utils.tools import TOOL_DEFINITIONS, AVAILABLE_TOOLS

load_dotenv(".env.local")


@csrf_exempt  # CSRF exempt for API endpoint (standard for REST APIs)
@api_view(["POST"])
def handle_chat_data(request):
    """
    Handle chat data streaming endpoint compatible with Vercel AI SDK Data Stream Protocol.
    CSRF protection is exempted for this API endpoint as it's a REST API.
    """
    protocol = request.GET.get("protocol", "data")

    # Get request data - handle both DRF request.data and raw JSON
    try:
        if hasattr(request, "data"):
            messages_data = request.data.get("messages", [])
        else:
            import json

            body = (
                request.body.decode("utf-8")
                if isinstance(request.body, bytes)
                else request.body
            )
            data = json.loads(body) if body else {}
            messages_data = data.get("messages", [])
    except Exception as e:
        return Response(
            {"error": f"Invalid request data: {str(e)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Validate and deserialize request data
    serializer = ChatRequestSerializer(data={"messages": messages_data})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Convert serializer data to ClientMessage objects
    messages_data = serializer.validated_data["messages"]
    messages = []

    for msg_data in messages_data:
        # Convert parts if they exist
        parts = None
        if msg_data.get("parts"):
            parts = [ClientMessagePart(**part_data) for part_data in msg_data["parts"]]

        # Convert attachments if they exist
        attachments = None
        if msg_data.get("experimental_attachments"):
            attachments = [
                ClientAttachment(**att_data)
                for att_data in msg_data["experimental_attachments"]
            ]

        # Convert tool invocations if they exist
        tool_invocations = None
        if msg_data.get("toolInvocations"):
            tool_invocations = [
                ToolInvocation(**ti_data) for ti_data in msg_data["toolInvocations"]
            ]

        message = ClientMessage(
            role=msg_data["role"],
            content=msg_data.get("content"),
            parts=parts,
            experimental_attachments=attachments,
            toolInvocations=tool_invocations,
        )
        messages.append(message)

    # Convert to OpenAI format
    openai_messages = convert_to_openai_messages(messages)

    # Initialize OpenAI client with Vercel OIDC token or fallback to API key
    use_ai_gateway = False
    try:
        api_key = oidc.get_vercel_oidc_token()
        use_ai_gateway = True  # Use AI Gateway when OIDC token is available (Vercel)
    except Exception:
        # Fallback to environment variable if OIDC token is not available (local dev)
        api_key = os.getenv("OPENAI_API_KEY")
        use_ai_gateway = False  # Use OpenAI API directly when running locally

    # Check if API key is available
    if not api_key:
        return Response(
            {
                "error": "OpenAI API key not found. Please set OPENAI_API_KEY environment variable or configure Vercel OIDC token."
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # Use AI Gateway on Vercel, OpenAI API directly for local development
    if use_ai_gateway:
        client = OpenAI(api_key=api_key, base_url="https://ai-gateway.vercel.sh/v1")
    else:
        client = OpenAI(api_key=api_key)  # Use OpenAI API directly

    # Create streaming response
    response = StreamingHttpResponse(
        stream_text(
            client, openai_messages, TOOL_DEFINITIONS, AVAILABLE_TOOLS, protocol
        ),
        content_type="text/event-stream",
    )

    # Set required headers for Vercel AI SDK
    response["x-vercel-ai-ui-message-stream"] = "v1"
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    # Note: Connection header is handled automatically by the server (hop-by-hop header)

    # CORS headers (django-cors-headers handles this, but we set explicitly for streaming)
    response["Access-Control-Allow-Origin"] = request.META.get("HTTP_ORIGIN", "*")
    response["Access-Control-Allow-Credentials"] = "true"
    response["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    response["Access-Control-Allow-Headers"] = (
        "Content-Type, Authorization, X-CSRFToken"
    )

    if protocol:
        response["x-vercel-ai-protocol"] = protocol

    return response


@ensure_csrf_cookie
@api_view(["GET"])
def get_csrf_token(request):
    """
    Endpoint to get CSRF token for frontend.
    This is optional since we're using @csrf_exempt on the API endpoint,
    but useful if you want to enable CSRF protection in the future.
    """
    csrf_token = get_token(request)
    return JsonResponse({"csrfToken": csrf_token})
