from rest_framework import serializers


class TaskSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    uuid = serializers.CharField(read_only=True)
    title = serializers.CharField(required=True, allow_blank=False)
    description = serializers.CharField(required=False, allow_blank=True)
    status = serializers.ChoiceField(
        choices=["pendiente", "completada", "pospuesta"],
        required=False,
        default="pendiente",
    )
    due_date = serializers.DateTimeField(required=False, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True, allow_null=True)
    created_by = serializers.CharField(required=False, allow_blank=True)
    is_deleted = serializers.BooleanField(read_only=True)
