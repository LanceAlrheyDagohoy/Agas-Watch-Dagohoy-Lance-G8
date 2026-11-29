
from django.contrib import admin
from .models import Barangay, Zone


@admin.register(Barangay)
class BarangayAdmin(admin.ModelAdmin):
    list_display = ("name", "municipality", "province")
    search_fields = ("name", "municipality", "province")


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = (
        "zone_name",
        "barangay",
        "is_active",
    )
    list_filter = ("is_active", "barangay")
    search_fields = ("zone_name", "barangay__name")
