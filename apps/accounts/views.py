"""Views for registration, login and the personal cabinet."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from apps.appointments.models import Appointment, DiagnosticResult

from .forms import LoginForm, ProfileForm, PublicRegistrationForm


def register(request):
    """Register a new patient and log them in immediately."""
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = PublicRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                "Регистрация завершена. Добро пожаловать в личный кабинет!",
            )
            return redirect("accounts:profile")
    else:
        form = PublicRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    """Authenticate a user by email and password."""
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            messages.success(request, "Вы успешно вошли в личный кабинет.")
            return redirect("accounts:profile")
    else:
        form = LoginForm(request)

    return render(
        request,
        "accounts/login.html",
        {"form": form, "next": request.GET.get("next", "")},
    )


def logout_view(request):
    """End the current session (POST only)."""
    if request.method == "POST":
        logout(request)
        messages.info(request, "Вы вышли из личного кабинета.")
    return redirect("core:home")


@login_required
def profile(request):
    """Show and update the current user's personal data."""
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Личные данные обновлены.")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)

    context = {
        "form": form,
        "appointments_count": Appointment.objects.filter(
            user=request.user
        ).count(),
        "results_count": DiagnosticResult.objects.filter(
            user=request.user, is_published=True
        ).count(),
    }
    return render(request, "accounts/profile.html", context)
