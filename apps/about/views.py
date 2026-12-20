"""View for the about page."""

from django.shortcuts import render

from .models import Doctor, Milestone, Value


def about(request):
    """Show company history, mission, values and the medical team."""
    context = {
        "doctors": Doctor.objects.filter(is_active=True),
        "values": Value.objects.filter(is_active=True),
        "milestones": Milestone.objects.filter(is_active=True),
    }
    return render(request, "about.html", context)
