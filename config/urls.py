"""Root URL configuration for the MedDiagnostics project."""

from django.contrib import admin
from django.urls import include, path

from .views import serve_public_media

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("appointments/", include("apps.appointments.urls")),
    path("services/", include("apps.services.urls")),
    path("", include("apps.core.urls")),
    path("media/<path:path>", serve_public_media, name="serve_public_media"),
]
