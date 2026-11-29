
from django.contrib import admin
from .models import Barangay, Zone, WaterReport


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


@admin.register(WaterReport)
class WaterReportAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "zone",
        "status",
        "reported_at",
    )

    list_filter = (
        "status",
        "reported_at",
        "zone__barangay",
    )

    search_fields = (
        "user__username",
        "user__full_name",
        "zone__zone_name",
        "zone__barangay__name",
        "remarks",
    )

    readonly_fields = ("reported_at",)

    date_hierarchy = "reported_at"
