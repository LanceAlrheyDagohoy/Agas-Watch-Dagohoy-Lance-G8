
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        ZONE_MANAGER = "ZONE_MANAGER", "Zone Manager"
        RESIDENT = "RESIDENT", "Resident"

    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    contact_number = models.CharField(max_length=20, blank=True)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.RESIDENT,
    )

    selected_zone = models.ForeignKey(
    "monitoring.Zone",
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="users",
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
