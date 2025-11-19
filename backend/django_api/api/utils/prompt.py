import json
from typing import Any, List, Optional
from openai.types.chat.chat_completion_message_param import ChatCompletionMessageParam


class ToolInvocationState:
    CALL = "call"
    PARTIAL_CALL = "partial-call"
    RESULT = "result"


class ClientAttachment:
    def __init__(self, name: str, contentType: str, url: str):
        self.name = name
        self.contentType = contentType
        self.url = url


class ToolInvocation:
    def __init__(
        self, state: str, toolCallId: str, toolName: str, args: Any, result: Any
    ):
        self.state = state
        self.toolCallId = toolCallId
        self.toolName = toolName
        self.args = args
        self.result = result


class ClientMessagePart:
    def __init__(
        self,
        type: str,
        text: Optional[str] = None,
        contentType: Optional[str] = None,
        url: Optional[str] = None,
        data: Optional[Any] = None,
        toolCallId: Optional[str] = None,
        toolName: Optional[str] = None,
        state: Optional[str] = None,
        input: Optional[Any] = None,
        output: Optional[Any] = None,
        args: Optional[Any] = None,
        **kwargs,
    ):
        self.type = type
        self.text = text
        self.contentType = contentType
        self.url = url
        self.data = data
        self.toolCallId = toolCallId
        self.toolName = toolName
        self.state = state
        self.input = input
        self.output = output
        self.args = args


class ClientMessage:
    def __init__(
        self,
        role: str,
        content: Optional[str] = None,
        parts: Optional[List[ClientMessagePart]] = None,
        experimental_attachments: Optional[List[ClientAttachment]] = None,
        toolInvocations: Optional[List[ToolInvocation]] = None,
    ):
        self.role = role
        self.content = content
        self.parts = parts
        self.experimental_attachments = experimental_attachments
        self.toolInvocations = toolInvocations


def convert_to_openai_messages(
    messages: List[ClientMessage],
) -> List[ChatCompletionMessageParam]:
    openai_messages = []

    for message in messages:
        message_parts: List[dict] = []
        tool_calls = []
        tool_result_messages = []

        if message.parts:
            for part in message.parts:
                if part.type == "text":
                    # Ensure empty strings default to ''
                    message_parts.append({"type": "text", "text": part.text or ""})

                elif part.type == "file":
                    if (
                        part.contentType
                        and part.contentType.startswith("image")
                        and part.url
                    ):
                        message_parts.append(
                            {"type": "image_url", "image_url": {"url": part.url}}
                        )
                    elif part.url:
                        # Fall back to including the URL as text if we cannot map the file directly.
                        message_parts.append({"type": "text", "text": part.url})

                elif part.type.startswith("tool-"):
                    tool_call_id = part.toolCallId
                    tool_name = part.toolName or part.type.replace("tool-", "", 1)

                    if tool_call_id and tool_name:
                        should_emit_tool_call = False

                        if part.state and any(
                            keyword in part.state for keyword in ("call", "input")
                        ):
                            should_emit_tool_call = True

                        if part.input is not None or part.args is not None:
                            should_emit_tool_call = True

                        if should_emit_tool_call:
                            arguments = (
                                part.input if part.input is not None else part.args
                            )
                            if isinstance(arguments, str):
                                serialized_arguments = arguments
                            else:
                                serialized_arguments = json.dumps(arguments or {})

                            tool_calls.append(
                                {
                                    "id": tool_call_id,
                                    "type": "function",
                                    "function": {
                                        "name": tool_name,
                                        "arguments": serialized_arguments,
                                    },
                                }
                            )

                        if part.state == "output-available" and part.output is not None:
                            tool_result_messages.append(
                                {
                                    "role": "tool",
                                    "tool_call_id": tool_call_id,
                                    "content": json.dumps(part.output),
                                }
                            )

        elif message.content is not None:
            message_parts.append({"type": "text", "text": message.content})

        if not message.parts and message.experimental_attachments:
            for attachment in message.experimental_attachments:
                if attachment.contentType.startswith("image"):
                    message_parts.append(
                        {"type": "image_url", "image_url": {"url": attachment.url}}
                    )

                elif attachment.contentType.startswith("text"):
                    message_parts.append({"type": "text", "text": attachment.url})

        if message.toolInvocations:
            for toolInvocation in message.toolInvocations:
                tool_calls.append(
                    {
                        "id": toolInvocation.toolCallId,
                        "type": "function",
                        "function": {
                            "name": toolInvocation.toolName,
                            "arguments": json.dumps(toolInvocation.args),
                        },
                    }
                )

        if message_parts:
            if len(message_parts) == 1 and message_parts[0]["type"] == "text":
                content_payload = message_parts[0]["text"]
            else:
                content_payload = message_parts
        else:
            # Ensure that we always provide some content for OpenAI
            content_payload = ""

        openai_message: ChatCompletionMessageParam = {
            "role": message.role,
            "content": content_payload,
        }

        if tool_calls:
            openai_message["tool_calls"] = tool_calls

        openai_messages.append(openai_message)

        if message.toolInvocations:
            for toolInvocation in message.toolInvocations:
                tool_message = {
                    "role": "tool",
                    "tool_call_id": toolInvocation.toolCallId,
                    "content": json.dumps(toolInvocation.result),
                }

                openai_messages.append(tool_message)

        openai_messages.extend(tool_result_messages)

    return openai_messages
