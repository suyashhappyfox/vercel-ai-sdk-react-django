from rest_framework import serializers


class ClientAttachmentSerializer(serializers.Serializer):
    name = serializers.CharField()
    contentType = serializers.CharField()
    url = serializers.CharField()


class ClientMessagePartSerializer(serializers.Serializer):
    type = serializers.CharField()
    text = serializers.CharField(required=False, allow_null=True)
    contentType = serializers.CharField(required=False, allow_null=True)
    url = serializers.CharField(required=False, allow_null=True)
    data = serializers.JSONField(required=False, allow_null=True)
    toolCallId = serializers.CharField(required=False, allow_null=True)
    toolName = serializers.CharField(required=False, allow_null=True)
    state = serializers.CharField(required=False, allow_null=True)
    input = serializers.JSONField(required=False, allow_null=True)
    output = serializers.JSONField(required=False, allow_null=True)
    args = serializers.JSONField(required=False, allow_null=True)


class ToolInvocationSerializer(serializers.Serializer):
    state = serializers.CharField()
    toolCallId = serializers.CharField()
    toolName = serializers.CharField()
    args = serializers.JSONField()
    result = serializers.JSONField()


class ClientMessageSerializer(serializers.Serializer):
    role = serializers.CharField()
    content = serializers.CharField(required=False, allow_null=True)
    parts = ClientMessagePartSerializer(many=True, required=False, allow_null=True)
    experimental_attachments = ClientAttachmentSerializer(
        many=True, required=False, allow_null=True
    )
    toolInvocations = ToolInvocationSerializer(
        many=True, required=False, allow_null=True
    )


class ChatRequestSerializer(serializers.Serializer):
    messages = ClientMessageSerializer(many=True)
