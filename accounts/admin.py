from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Agas-Watch profile", {"fields": ("full_name", "contact_number", "role")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Agas-Watch profile", {"fields": ("full_name", "email", "role")}),
    )
    list_display = ("username", "email", "full_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("username", "email", "full_name")
