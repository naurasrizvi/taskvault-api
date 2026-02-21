from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Roles(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        MANAGER = "MANAGER", "Manager"
        EMPLOYEE = "EMPLOYEE", "Employee"

    role = models.CharField(
        max_length=20,
        choices=Roles.choices,
        default=Roles.EMPLOYEE,
        db_index=True,
    )

    def is_admin(self) -> bool:
        return self.role == self.Roles.ADMIN

    def is_manager(self) -> bool:
        return self.role == self.Roles.MANAGER

    def is_employee(self) -> bool:
        return self.role == self.Roles.EMPLOYEE

