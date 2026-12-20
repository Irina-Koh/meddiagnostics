"""URLs for public pages."""

from django.urls import path

from apps.about.views import about

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", about, name="about"),
    path("contacts/", views.contacts, name="contacts"),
]
