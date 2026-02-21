import logging

from django.db.models import QuerySet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from accounts.models import User
from .filters import TaskFilter
from .models import Task
from .permissions import TaskPermission
from .serializers import TaskSerializer

logger = logging.getLogger("taskvault")


class TaskViewSet(viewsets.ModelViewSet):
    """
    Task CRUD with role-based access control.
    """

    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated, TaskPermission]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "task-detail"
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    filterset_class = TaskFilter
    search_fields = ("title", "description")
    ordering_fields = ("deadline", "priority", "created_at", "status")

    def get_queryset(self) -> QuerySet[Task]:
        user: User = self.request.user
        qs = (
            Task.objects.select_related("created_by", "assigned_to")
            .all()
            .order_by("-created_at")
        )
        if user.role == User.Roles.EMPLOYEE:
            qs = qs.filter(assigned_to=user)
        return qs

    def perform_create(self, serializer):
        user: User = self.request.user
        if user.role not in {User.Roles.ADMIN, User.Roles.MANAGER}:
            logger.warning(
                "Suspicious create attempt by non-manager/employee user %s",
                user.username,
            )
            from rest_framework.exceptions import PermissionDenied

            raise PermissionDenied("Only Admins and Managers can create tasks.")

        serializer.save(created_by=user)

    def destroy(self, request, *args, **kwargs):
        user: User = request.user
        if user.role == User.Roles.EMPLOYEE:
            logger.warning("Employee %s attempted to delete a task.", user.username)
            return Response(
                {"detail": "Employees are not allowed to delete tasks."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().destroy(request, *args, **kwargs)

