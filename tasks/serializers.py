from datetime import datetime

from django.utils import timezone
from rest_framework import serializers

from accounts.models import User
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    created_by = serializers.ReadOnlyField(source="created_by.username")
    assigned_to_username = serializers.SerializerMethodField()

    @staticmethod
    def get_assigned_to_username(obj) -> str | None:
        return obj.assigned_to.username if obj.assigned_to else None

    class Meta:
        model = Task
        fields = (
            "id",
            "title",
            "description",
            "priority",
            "status",
            "deadline",
            "created_at",
            "updated_at",
            "created_by",
            "assigned_to",
            "assigned_to_username",
        )
        read_only_fields = ("id", "created_at", "updated_at", "created_by", "assigned_to_username")

    def validate_deadline(self, value: datetime):
        if value and value < timezone.now():
            raise serializers.ValidationError("Deadline cannot be in the past.")
        return value

    def validate(self, attrs):
        """
        Enforce that Employees can only update the status field of their own tasks.
        """
        request = self.context.get("request")
        instance: Task | None = getattr(self, "instance", None)
        if not request or not request.user.is_authenticated or not instance:
            return attrs

        user: User = request.user
        if user.role == User.Roles.EMPLOYEE:
            # Determine which fields are changing
            changed_fields = {key for key, value in attrs.items() if getattr(instance, key) != value}
            # Employees may only change status on tasks assigned to them
            if instance.assigned_to_id != user.id:
                raise serializers.ValidationError("You can only modify tasks assigned to you.")
            if changed_fields - {"status"}:
                raise serializers.ValidationError("Employees can only update the task status.")
        return attrs

