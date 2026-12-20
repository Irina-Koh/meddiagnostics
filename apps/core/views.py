"""Views for public pages of the website."""

from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from apps.about.models import Doctor, Milestone, Value
from apps.services.models import Service, ServiceCategory

from .forms import ContactForm
from .models import SiteSettings


def _process_feedback(request, fallback_url):
    """Validate and save a feedback message; return form and redirect."""
    if request.method != "POST":
        return ContactForm(), None

    form = ContactForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(
            request,
            "Спасибо! Ваше сообщение отправлено — мы свяжемся с вами в "
            "ближайшее время.",
        )
        next_url = request.POST.get("next", "")
        if next_url and url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return form, redirect(next_url)
        return form, redirect(fallback_url)
    messages.error(request, "Проверьте правильность заполнения формы.")
    return form, None


def home(request):
    """Show the company overview, popular services and feedback form."""
    form, response = _process_feedback(request, "core:home")
    if response:
        return response

    site = SiteSettings.load()
    popular = list(
        Service.objects.filter(is_active=True, is_popular=True)
        .select_related("category")[:6]
    )
    if not popular:
        popular = list(
            Service.objects.filter(is_active=True).select_related("category")[:6]
        )

    context = {
        "site": site,
        "form": form,
        "services": popular,
        "categories": ServiceCategory.objects.filter(is_active=True)[:6],
        "doctors": Doctor.objects.filter(is_active=True)[:3],
        "values": Value.objects.filter(is_active=True)[:4],
        "milestones": Milestone.objects.filter(is_active=True)[:4],
        "services_count": Service.objects.filter(is_active=True).count(),
        "doctors_count": Doctor.objects.filter(is_active=True).count(),
    }
    return render(request, "home.html", context)


def contacts(request):
    """Show contacts, a map and the feedback form."""
    form, response = _process_feedback(request, "core:contacts")
    if response:
        return response

    return render(
        request,
        "contacts.html",
        {"site": SiteSettings.load(), "form": form},
    )
