
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import OuterRef, Subquery, Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST, require_http_methods

from .decorators import resident_required, zone_manager_required
from .forms import (
    RegistrationForm,
    ProfileForm,
    ZoneSelectionForm,
    WaterReportForm,
)
from .models import User
from monitoring.models import WaterReport, Barangay, Zone
from monitoring.services import get_active_community_alerts


# =========================================
# REGISTRATION
# =========================================

@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                user = form.save()

            login(request, user)

            messages.success(
                request,
                "Your Agas-Watch account was created successfully."
            )

            return redirect("dashboard")

        messages.error(request, "Please correct the errors below.")

    else:
        form = RegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )


# =========================================
# DASHBOARD REDIRECTION
# =========================================

@login_required
def dashboard_redirect(request):

    if request.user.role == User.Role.ZONE_MANAGER:
        return redirect("manager_dashboard")

    elif request.user.role == User.Role.RESIDENT:
        return redirect("resident_dashboard")

    elif request.user.role == User.Role.ADMIN:
        if request.user.is_staff:
            return redirect("admin_dashboard")

        raise PermissionDenied(
            "You do not have permission to access the Admin Dashboard."
        )

    raise PermissionDenied(
        "Your account does not have a valid assigned role."
    )


# =========================================
# RESIDENT DASHBOARD
# =========================================

@require_http_methods(["GET", "POST"])
@resident_required
def resident_dashboard(request):

    if request.method == "POST":
        form = ZoneSelectionForm(
            request.POST,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your Barangay and Zone have been saved successfully."
            )

            return redirect("resident_dashboard")

        messages.error(
            request,
            "Please correct the errors in your zone selection."
        )

    else:
        form = ZoneSelectionForm(user=request.user)

    selected_zone = request.user.selected_zone

    twenty_four_hours_ago = timezone.now() - timedelta(hours=24)

    # =========================================
    # COMMUNITY CONTRIBUTION STATISTICS
    # All-time reports across Talisay City.
    # =========================================

    community_stats = WaterReport.objects.aggregate(
        total_reports=Count("id"),
        strong_reports=Count(
            "id",
            filter=Q(status=WaterReport.Status.STRONG)
        ),
        weak_reports=Count(
            "id",
            filter=Q(status=WaterReport.Status.WEAK)
        ),
        no_water_reports=Count(
            "id",
            filter=Q(status=WaterReport.Status.NO_WATER)
        ),
    )

    community_stats["active_zones"] = Zone.objects.filter(
        is_active=True
    ).count()

    # =========================================
    # COMMUNITY ALERTS
    # At least 3 No Water reports within
    # the rolling previous hour.
    # =========================================

    community_alerts = []

    if selected_zone and selected_zone.is_active:
        community_alerts = get_active_community_alerts(
            zone=selected_zone
        )

    # =========================================
    # ZONE TRACKER AND RECENT REPORTS
    # Latest 5 reports within the last 24 hours.
    # =========================================

    zone_tracker_report = None
    latest_water_report = None

    if selected_zone and selected_zone.is_active:

        zone_reports = WaterReport.objects.filter(
            zone=selected_zone,
            reported_at__gte=twenty_four_hours_ago
        ).select_related(
            "user",
            "zone",
            "zone__barangay"
        ).order_by(
            "-reported_at"
        )

        zone_tracker_report = zone_reports.first()
        recent_reports = zone_reports[:5]
        latest_water_report = zone_tracker_report

    else:
        recent_reports = WaterReport.objects.none()

    # =========================================
    # RESIDENT'S OWN REPORTS
    # =========================================

    my_reports = WaterReport.objects.filter(
        user=request.user
    ).select_related(
        "zone",
        "zone__barangay"
    ).order_by(
        "-reported_at"
    )[:5]

    my_reports_count = WaterReport.objects.filter(
        user=request.user
    ).count()

    return render(
        request,
        "accounts/resident_dashboard.html",
        {
            "zone_form": form,
            "selected_zone": selected_zone,
            "recent_reports": recent_reports,
            "latest_water_report": latest_water_report,
            "zone_tracker_report": zone_tracker_report,
            "community_alerts": community_alerts,
            "my_reports": my_reports,
            "my_reports_count": my_reports_count,
            "community_stats": community_stats,
        }
    )


# =========================================
# WATER STATUS MAP
# =========================================

@resident_required
def water_status_map(request):

    twenty_four_hours_ago = timezone.now() - timedelta(hours=24)

    latest_status_subquery = WaterReport.objects.filter(
        zone=OuterRef("pk"),
        reported_at__gte=twenty_four_hours_ago
    ).order_by(
        "-reported_at"
    ).values("status")[:1]

    latest_reported_at_subquery = WaterReport.objects.filter(
        zone=OuterRef("pk"),
        reported_at__gte=twenty_four_hours_ago
    ).order_by(
        "-reported_at"
    ).values("reported_at")[:1]

    zones = Zone.objects.filter(
        is_active=True
    ).select_related(
        "barangay"
    ).annotate(
        latest_status=Subquery(latest_status_subquery),
        latest_reported_at=Subquery(latest_reported_at_subquery),
    ).order_by(
        "barangay__name",
        "zone_name"
    )

    zone_map_data = []

    for zone in zones:

        status = zone.latest_status or "UNKNOWN"

        zone_map_data.append({
            "id": zone.id,
            "barangay": zone.barangay.name,
            "zone_name": zone.zone_name,
            "status": status,
            "reported_at": (
                zone.latest_reported_at.isoformat()
                if zone.latest_reported_at
                else None
            ),
            "latitude": (
                float(zone.latitude)
                if zone.latitude is not None
                else None
            ),
            "longitude": (
                float(zone.longitude)
                if zone.longitude is not None
                else None
            ),
        })

    return render(
        request,
        "accounts/water_status_map.html",
        {
            "zones": zones,
            "zone_map_data": zone_map_data,
            "total_zones": len(zone_map_data),
        }
    )


# =========================================
# SUBMIT WATER REPORT
# =========================================

@require_http_methods(["GET", "POST"])
@resident_required
def submit_water_report(request):

    selected_zone = request.user.selected_zone

    if not selected_zone or not selected_zone.is_active:
        messages.warning(
            request,
            "Please select an active Barangay and Zone before submitting a report."
        )
        return redirect("resident_dashboard")

    if request.method == "POST":
        form = WaterReportForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                report = form.save(commit=False)
                report.user = request.user
                report.zone = selected_zone
                report.save()

            messages.success(
                request,
                "Your water status report has been submitted successfully."
            )

            return redirect("resident_dashboard")

        messages.error(
            request,
            "Please correct the errors in your water report."
        )

    else:
        form = WaterReportForm()

    return render(
        request,
        "accounts/submit_water_report.html",
        {
            "form": form,
            "selected_zone": selected_zone,
        }
    )


# =========================================
# RESIDENT REPORT HISTORY
# =========================================

@resident_required
def resident_report_history(request):

    twenty_four_hours_ago = timezone.now() - timedelta(hours=24)

    reports = WaterReport.objects.filter(
        user=request.user,
        reported_at__gte=twenty_four_hours_ago
    ).select_related(
        "zone",
        "zone__barangay"
    ).order_by("-reported_at")

    return render(
        request,
        "accounts/resident_report_history.html",
        {
            "reports": reports,
            "total_reports": reports.count(),
        }
    )


# =========================================
# EDIT WATER REPORT
# =========================================

@require_http_methods(["GET", "POST"])
@resident_required
def edit_water_report(request, report_id):

    report = get_object_or_404(
        WaterReport,
        id=report_id,
        user=request.user
    )

    if request.method == "POST":
        form = WaterReportForm(
            request.POST,
            instance=report
        )

        if form.is_valid():
            with transaction.atomic():
                form.save()

            messages.success(
                request,
                "Your water report was updated successfully."
            )

            return redirect("resident_report_history")

        messages.error(
            request,
            "Please correct the errors in your water report."
        )

    else:
        form = WaterReportForm(instance=report)

    return render(
        request,
        "accounts/edit_water_report.html",
        {
            "form": form,
            "report": report,
        }
    )


# =========================================
# DELETE WATER REPORT
# =========================================

@resident_required
@require_POST
def delete_water_report(request, report_id):

    report = get_object_or_404(
        WaterReport,
        id=report_id,
        user=request.user
    )

    report.delete()

    messages.success(
        request,
        "Your water report was deleted successfully."
    )

    return redirect("resident_report_history")


# =========================================
# COMMUNITY REPORTS
# =========================================

@resident_required
def community_reports(request):

    barangays = Barangay.objects.order_by("name")

    selected_barangay_id = request.GET.get(
        "barangay", ""
    ).strip()

    selected_zone_id = request.GET.get(
        "zone", ""
    ).strip()

    selected_barangay = None
    selected_zone = None

    if selected_barangay_id:
        try:
            selected_barangay = Barangay.objects.filter(
                pk=int(selected_barangay_id)
            ).first()

        except (ValueError, TypeError):
            selected_barangay = None

        if not selected_barangay:
            selected_barangay_id = ""

            messages.warning(
                request,
                "The selected Barangay is invalid."
            )

    if selected_barangay:
        zones = Zone.objects.filter(
            barangay=selected_barangay,
            is_active=True
        ).order_by("zone_name")

    else:
        zones = Zone.objects.none()

    if selected_zone_id:
        try:
            selected_zone = Zone.objects.filter(
                pk=int(selected_zone_id),
                barangay=selected_barangay,
                is_active=True
            ).first() if selected_barangay else None

        except (ValueError, TypeError):
            selected_zone = None

        if not selected_zone:
            selected_zone_id = ""

            messages.warning(
                request,
                "Please select a valid Zone belonging to your chosen Barangay."
            )

    reports = WaterReport.objects.select_related(
        "user",
        "zone",
        "zone__barangay"
    ).order_by("-reported_at")

    if selected_barangay:
        reports = reports.filter(
            zone__barangay=selected_barangay
        )

    if selected_zone:
        reports = reports.filter(
            zone=selected_zone
        )

    paginator = Paginator(reports, 20)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "accounts/community_reports.html",
        {
            "barangays": barangays,
            "zones": zones,
            "selected_barangay": selected_barangay,
            "selected_zone": selected_zone,
            "selected_barangay_id": selected_barangay_id,
            "selected_zone_id": selected_zone_id,
            "reports": page_obj,
            "page_obj": page_obj,
            "total_reports": paginator.count,
        }
    )


# =========================================
# ZONE MANAGER DASHBOARD
# =========================================

@zone_manager_required
def manager_dashboard(request):

    assigned_zone = request.user.selected_zone

    twenty_four_hours_ago = timezone.now() - timedelta(hours=24)

    zone_stats = {
        "total_reports": 0,
        "strong_reports": 0,
        "weak_reports": 0,
        "no_water_reports": 0,
    }

    latest_water_report = None
    recent_reports = WaterReport.objects.none()
    community_alerts = []

    has_active_zone = (
        assigned_zone is not None
        and assigned_zone.is_active
    )

    if has_active_zone:

        zone_stats = WaterReport.objects.filter(
            zone=assigned_zone
        ).aggregate(
            total_reports=Count("id"),
            strong_reports=Count(
                "id",
                filter=Q(status=WaterReport.Status.STRONG)
            ),
            weak_reports=Count(
                "id",
                filter=Q(status=WaterReport.Status.WEAK)
            ),
            no_water_reports=Count(
                "id",
                filter=Q(status=WaterReport.Status.NO_WATER)
            ),
        )

        latest_water_report = WaterReport.objects.filter(
            zone=assigned_zone,
            reported_at__gte=twenty_four_hours_ago
        ).select_related(
            "user",
            "zone",
            "zone__barangay"
        ).order_by(
            "-reported_at"
        ).first()

        recent_reports = WaterReport.objects.filter(
            zone=assigned_zone,
            reported_at__gte=twenty_four_hours_ago
        ).select_related(
            "user",
            "zone",
            "zone__barangay"
        ).order_by(
            "-reported_at"
        )[:10]

        community_alerts = get_active_community_alerts(
            zone=assigned_zone
        )

    return render(
        request,
        "accounts/manager_dashboard.html",
        {
            "assigned_zone": assigned_zone,
            "has_active_zone": has_active_zone,
            "zone_stats": zone_stats,
            "latest_water_report": latest_water_report,
            "recent_reports": recent_reports,
            "community_alerts": community_alerts,
        }
    )


# =========================================
# ADMIN DASHBOARD
# =========================================

@login_required
def admin_dashboard(request):

    if (
        request.user.role != User.Role.ADMIN
        or not request.user.is_staff
    ):
        raise PermissionDenied(
            "You do not have permission to access the Admin Dashboard."
        )

    # =====================================
    # USER STATISTICS
    # =====================================

    user_stats = {
        "total_users": User.objects.count(),
        "total_residents": User.objects.filter(
            role=User.Role.RESIDENT
        ).count(),
        "total_zone_managers": User.objects.filter(
            role=User.Role.ZONE_MANAGER
        ).count(),
        "total_admins": User.objects.filter(
            role=User.Role.ADMIN
        ).count(),
        "active_users": User.objects.filter(
            is_active=True
        ).count(),
    }

    # =====================================
    # LOCATION STATISTICS
    # =====================================

    location_stats = {
        "total_barangays": Barangay.objects.count(),
        "total_zones": Zone.objects.count(),
        "active_zones": Zone.objects.filter(
            is_active=True
        ).count(),
        "inactive_zones": Zone.objects.filter(
            is_active=False
        ).count(),
    }

    # =====================================
    # WATER REPORT STATISTICS
    # All-time reports across all Zones.
    # =====================================

    report_stats = WaterReport.objects.aggregate(
        total_reports=Count("id"),
        strong_reports=Count(
            "id",
            filter=Q(status=WaterReport.Status.STRONG)
        ),
        weak_reports=Count(
            "id",
            filter=Q(status=WaterReport.Status.WEAK)
        ),
        no_water_reports=Count(
            "id",
            filter=Q(status=WaterReport.Status.NO_WATER)
        ),
    )

    # =====================================
    # RECENT COMMUNITY ACTIVITY
    # Latest 10 reports across all Zones.
    # =====================================

    recent_reports = WaterReport.objects.select_related(
        "user",
        "zone",
        "zone__barangay"
    ).order_by(
        "-reported_at"
    )[:10]

    return render(
        request,
        "accounts/admin_dashboard.html",
        {
            "user_stats": user_stats,
            "location_stats": location_stats,
            "report_stats": report_stats,
            "recent_reports": recent_reports,
        }
    )


# =========================================
# USER PROFILE
# =========================================

@login_required
def profile_view(request):

    return render(
        request,
        "accounts/profile.html"
    )


# =========================================
# EDIT USER PROFILE
# =========================================

@require_http_methods(["GET", "POST"])
@login_required
def profile_edit(request):

    if request.method == "POST":
        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your profile was updated successfully."
            )

            return redirect("profile")

        messages.error(
            request,
            "Please correct the errors below."
        )

    else:
        form = ProfileForm(instance=request.user)

    return render(
        request,
        "accounts/profile_edit.html",
        {"form": form}
    )


# =========================================
# CUSTOM ERROR PAGES
# =========================================

def custom_404(request, exception):
    return render(
        request,
        "404.html",
        status=404
    )


def custom_500(request):
    return render(
        request,
        "500.html",
        status=500
    )
