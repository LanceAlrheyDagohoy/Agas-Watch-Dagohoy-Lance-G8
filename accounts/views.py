
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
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
            return redirect("admin:index")

        raise PermissionDenied(
            "You do not have permission to access the administration page."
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

    # =========================================
    # ZONE TRACKER
    # Latest report within the last 24 hours
    # determines the current Zone status.
    # =========================================

    zone_tracker_report = None

    if selected_zone and selected_zone.is_active:
        twenty_four_hours_ago = timezone.now() - timedelta(hours=24)

        zone_tracker_report = WaterReport.objects.filter(
            zone=selected_zone,
            reported_at__gte=twenty_four_hours_ago
        ).select_related(
            "user"
        ).order_by(
            "-reported_at"
        ).first()

        # Recent reports displayed on the dashboard
        zone_reports = WaterReport.objects.filter(
            zone=selected_zone
        ).select_related(
            "user",
            "zone",
            "zone__barangay"
        ).order_by(
            "-reported_at"
        )

        recent_reports = zone_reports[:5]
        latest_water_report = zone_reports.first()

    else:
        recent_reports = WaterReport.objects.none()
        latest_water_report = None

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
            "my_reports": my_reports,
            "my_reports_count": my_reports_count,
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

                # Assign the authenticated user and selected zone
                # through the server, not through submitted form data.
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

    # Only retrieve a report owned by the logged-in resident.
    get_report = get_object_or_404(
        WaterReport,
        id=report_id,
        user=request.user
    )

    if request.method == "POST":
        form = WaterReportForm(
            request.POST,
            instance=get_report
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
        form = WaterReportForm(instance=get_report)

    return render(
        request,
        "accounts/edit_water_report.html",
        {
            "form": form,
            "report": get_report,
        }
    )


# =========================================
# DELETE WATER REPORT
# =========================================

@resident_required
@require_POST
def delete_water_report(request, report_id):

    # Residents can only delete their own reports.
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
# COMMUNITY REPORTS WITH BARANGAY
# AND ZONE FILTERS
# =========================================

@resident_required
def community_reports(request):

    # Get all Barangays
    barangays = Barangay.objects.order_by("name")

    selected_barangay_id = request.GET.get(
        "barangay", ""
    ).strip()

    selected_zone_id = request.GET.get(
        "zone", ""
    ).strip()

    selected_barangay = None
    selected_zone = None

    # =========================================
    # VALIDATE SELECTED BARANGAY
    # =========================================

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

    # =========================================
    # GET ZONES BELONGING TO SELECTED BARANGAY
    # =========================================

    if selected_barangay:
        zones = Zone.objects.filter(
            barangay=selected_barangay,
            is_active=True
        ).order_by("zone_name")

    else:
        zones = Zone.objects.none()

    # =========================================
    # VALIDATE SELECTED ZONE
    # =========================================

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

    # =========================================
    # GET COMMUNITY WATER REPORTS
    # =========================================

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

    # =========================================
    # PAGINATION
    # =========================================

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

    return render(
        request,
        "accounts/manager_dashboard.html"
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