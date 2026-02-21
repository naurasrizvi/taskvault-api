from rest_framework.permissions import BasePermission

from .models import User


class IsAdmin(BasePermission):
    """
    Allows access only to users with Admin role.
    """

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "role", None) == User.Roles.ADMIN)


class IsAdminOrManager(BasePermission):
    """
    Allows access to Admin and Manager roles.
    """

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, "role", None) in {User.Roles.ADMIN, User.Roles.MANAGER}
        )

