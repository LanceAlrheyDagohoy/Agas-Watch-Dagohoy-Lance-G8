
from django.urls import path
from django.contrib.auth import views as auth_views

from . import views


urlpatterns = [
    path(
        "register/",
        views.register_view,
        name="register"
    ),

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    path(
        "dashboard/",
        views.dashboard_redirect,
        name="dashboard"
    ),

    # RESIDENT DASHBOARD
    path(
        "resident/",
        views.resident_dashboard,
        name="resident_dashboard"
    ),

    # COMMUNITY REPORTS
    path(
        "resident/community-reports/",
        views.community_reports,
        name="community_reports"
    ),

    # SUBMIT WATER REPORT
    path(
        "resident/report/",
        views.submit_water_report,
        name="submit_water_report"
    ),

    # EDIT WATER REPORT
    path(
        "resident/report/<int:report_id>/edit/",
        views.edit_water_report,
        name="edit_water_report"
    ),

    # DELETE WATER REPORT
    path(
        "resident/report/<int:report_id>/delete/",
        views.delete_water_report,
        name="delete_water_report"
    ),

    # RESIDENT REPORT HISTORY
    path(
        "resident/report-history/",
        views.resident_report_history,
        name="resident_report_history"
    ),

    # ZONE MANAGER
    path(
        "manager/",
        views.manager_dashboard,
        name="manager_dashboard"
    ),

    # PROFILE
    path(
        "profile/",
        views.profile_view,
        name="profile"
    ),

    path(
        "profile/edit/",
        views.profile_edit,
        name="profile_edit"
    ),
]
