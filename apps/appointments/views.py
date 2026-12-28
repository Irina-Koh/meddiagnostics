"""Views for booking, appointment history and diagnostic results."""

from datetime import datetime, time

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.about.models import Doctor

from .forms import AppointmentForm
from .models import Appointment, DiagnosticResult


@login_required
def booking(request):
    """Book a new appointment for the logged-in patient."""
    initial = {"date": timezone.localdate().isoformat()}
    service_id = request.GET.get("service")
    if service_id and service_id.isdigit():
        initial["service"] = int(service_id)

    if request.method == "POST":
        form = AppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Запись создана. Статус можно посмотреть в личном кабинете.",
            )
            return redirect("appointments:list")
    else:
        form = AppointmentForm(initial=initial, user=request.user)

    return render(request, "appointments/book.html", {"form": form})


@login_required
def appointment_list(request):
    """Show the current user's appointment history."""
    appointments = (
        Appointment.objects.filter(user=request.user)
        .select_related("service", "doctor")
        .order_by("-date", "-time")
    )
    return render(
        request,
        "appointments/list.html",
        {"appointments": appointments},
    )


@login_required
@require_POST
def cancel_appointment(request, pk):
    """Cancel an appointment that belongs to the current user."""
    appointment = get_object_or_404(
        Appointment, pk=pk, user=request.user
    )
    if appointment.status in {
        Appointment.Status.NEW,
        Appointment.Status.CONFIRMED,
    }:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
        messages.success(request, "Запись отменена.")
    else:
        messages.error(request, "Эту запись уже нельзя отменить.")
    return redirect("appointments:list")


@login_required
def result_list(request):
    """Show published diagnostic results of the current user."""
    results = (
        DiagnosticResult.objects.filter(user=request.user, is_published=True)
        .select_related("doctor", "appointment__service")
    )
    return render(request, "appointments/results.html", {"results": results})


@login_required
def download_result(request, pk):
    """Serve a published diagnostic result only to its owner."""
    result = get_object_or_404(
        DiagnosticResult,
        pk=pk,
        user=request.user,
        is_published=True,
    )
    if not result.file:
        raise Http404("Файл результата не загружен.")
    return FileResponse(
        result.file.open("rb"),
        as_attachment=True,
        filename=result.file.name.rsplit("/", 1)[-1],
    )


@login_required
def available_times(request, doctor_id, date_str):
    """Return free 30-minute slots as JSON for the booking form."""
    try:
        selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({"times": []}, status=400)

    slots = [time(hour, minute) for hour in range(8, 20) for minute in (0, 30)]
    if selected_date < timezone.localdate():
        return JsonResponse({"times": []})

    active = Appointment.objects.filter(date=selected_date).exclude(
        status=Appointment.Status.CANCELLED
    )
    own_times = set(
        active.filter(user=request.user).values_list("time", flat=True)
    )

    if doctor_id:
        busy_times = set(
            active.filter(doctor_id=doctor_id).values_list("time", flat=True)
        )
    else:
        doctor_count = Doctor.objects.filter(is_active=True).count() or 1
        occupied = active.values("time").annotate(total=Count("time"))
        busy_times = {
            item["time"] for item in occupied if item["total"] >= doctor_count
        }

    if selected_date == timezone.localdate():
        now_time = timezone.localtime().time().replace(second=0, microsecond=0)
        slots = [slot for slot in slots if slot > now_time]

    free = [
        slot
        for slot in slots
        if slot not in busy_times and slot not in own_times
    ]
    return JsonResponse(
        {
            "times": [
                {"value": slot.strftime("%H:%M"), "label": slot.strftime("%H:%M")}
                for slot in free
            ]
        }
    )
