from rest_framework.permissions import SAFE_METHODS, BasePermission

from accounts.models import User


class TaskPermission(BasePermission):
    """
    Role-based access control for Task operations.

    - Admin: full access.
    - Manager: full CRUD for all tasks.
    - Employee: read only their own tasks; can update status only; cannot delete.
    """

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        user: User = request.user
        if not user.is_authenticated:
            return False

        if user.role == User.Roles.ADMIN:
            return True

        if user.role == User.Roles.MANAGER:
            return True

        # Employee rules
        if request.method in SAFE_METHODS:
            return obj.assigned_to_id == user.id

        # No deletes for employees
        if request.method == "DELETE":
            return False

        # For updates, serializer enforces field-level constraints; here ensure ownership.
        return obj.assigned_to_id == user.id

