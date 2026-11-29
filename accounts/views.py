
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .decorators import resident_required, zone_manager_required
from .forms import (
    RegistrationForm,
    ProfileForm,
    ZoneSelectionForm,
    WaterReportForm,
)
from .models import User
from monitoring.models import WaterReport


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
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


@login_required
def dashboard_redirect(request):
    if request.user.role == User.Role.ZONE_MANAGER:
        return redirect("manager_dashboard")

    return redirect("resident_dashboard")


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

    if selected_zone:
        zone_reports = WaterReport.objects.filter(
            zone=selected_zone
        ).select_related(
            "user",
            "zone",
            "zone__barangay"
        ).order_by("-reported_at")

        recent_reports = zone_reports[:5]
        latest_water_report = zone_reports.first()

    else:
        recent_reports = WaterReport.objects.none()
        latest_water_report = None

    my_reports = WaterReport.objects.filter(
        user=request.user
    ).select_related(
        "zone",
        "zone__barangay"
    ).order_by("-reported_at")[:5]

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
            "my_reports": my_reports,
            "my_reports_count": my_reports_count,
        }
    )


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


@resident_required
def resident_report_history(request):
    reports = WaterReport.objects.filter(
        user=request.user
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


@zone_manager_required
def manager_dashboard(request):
    return render(
        request,
        "accounts/manager_dashboard.html"
    )


@login_required
def profile_view(request):
    return render(
        request,
        "accounts/profile.html"
    )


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

        messages.error(request, "Please correct the errors below.")

    else:
        form = ProfileForm(instance=request.user)

    return render(
        request,
        "accounts/profile_edit.html",
        {"form": form}
    )
