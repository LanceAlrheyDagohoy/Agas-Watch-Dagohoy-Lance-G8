
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path(
        "",
        RedirectView.as_view(
            pattern_name="dashboard",
            permanent=False
        ),
    ),
]


# Custom error handlers
handler404 = "accounts.views.custom_404"
handler500 = "accounts.views.custom_500"
