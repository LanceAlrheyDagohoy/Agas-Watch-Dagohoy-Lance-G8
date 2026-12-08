
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone

from .models import WaterReport


def get_active_community_alerts(zone=None):
    """
    Return Zones with at least 3 No Water reports
    within the rolling previous hour.

    If a Zone is provided, only check that Zone.
    Otherwise, check all Zones.
    """

    one_hour_ago = timezone.now() - timedelta(hours=1)

    reports = WaterReport.objects.filter(
        status=WaterReport.Status.NO_WATER,
        reported_at__gte=one_hour_ago,
        zone__is_active=True,
    )

    if zone is not None:
        reports = reports.filter(zone=zone)

    alerts = (
        reports
        .values(
            "zone_id",
            "zone__zone_name",
            "zone__barangay__name",
            "zone__barangay__municipality",
        )
        .annotate(
            report_count=Count("id"),
        )
        .filter(
            report_count__gte=3,
        )
        .order_by("-report_count")
    )

    return list(alerts)
