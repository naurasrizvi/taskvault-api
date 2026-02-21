"""
FilterSet for Task list API: status, priority, assigned_to.
"""
import django_filters

from .models import Task


class TaskFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(choices=Task.Status.choices)
    priority = django_filters.ChoiceFilter(choices=Task.Priority.choices)
    assigned_to = django_filters.NumberFilter(field_name="assigned_to_id")

    class Meta:
        model = Task
        fields = ["status", "priority", "assigned_to"]
