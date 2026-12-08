
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        (
            "Agas-Watch Profile",
            {
                "fields": (
                    "full_name",
                    "contact_number",
                    "role",
                    "selected_zone",
                )
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Agas-Watch Profile",
            {
                "fields": (
                    "full_name",
                    "email",
                    "role",
                    "selected_zone",
                )
            },
        ),
    )

    list_display = (
        "username",
        "email",
        "full_name",
        "role",
        "selected_zone",
        "is_active",
        "is_staff",
    )

    list_filter = (
        "role",
        "selected_zone",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "username",
        "email",
        "full_name",
    )

    autocomplete_fields = ("selected_zone",)
