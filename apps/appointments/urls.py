"""URLs for appointments and results."""

from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("new/", views.booking, name="book"),
    path("", views.appointment_list, name="list"),
    path("<int:pk>/cancel/", views.cancel_appointment, name="cancel"),
    path("results/", views.result_list, name="results"),
    path(
        "results/<int:pk>/download/",
        views.download_result,
        name="result_download",
    ),
    path(
        "times/<int:doctor_id>/<str:date_str>/",
        views.available_times,
        name="available_times",
    ),
]
