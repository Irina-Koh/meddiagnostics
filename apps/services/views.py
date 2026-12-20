"""Views for the service catalogue and price list."""

from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Service, ServiceCategory


def service_list(request):
    """Show all active services, grouped by category."""
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()

    services = Service.objects.filter(is_active=True).select_related("category")
    if query:
        services = services.filter(
            Q(name__icontains=query)
            | Q(short_description__icontains=query)
            | Q(description__icontains=query)
        )
    if category_slug:
        services = services.filter(category__slug=category_slug)

    categories = ServiceCategory.objects.filter(is_active=True)
    popular = Service.objects.filter(is_active=True, is_popular=True)[:3]

    return render(
        request,
        "services/list.html",
        {
            "services": services,
            "categories": categories,
            "popular_services": popular,
            "query": query,
            "category_slug": category_slug,
        },
    )


def service_detail(request, slug):
    """Show a detailed description of one service."""
    service = get_object_or_404(
        Service.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    related = Service.objects.filter(
        category=service.category, is_active=True
    ).exclude(pk=service.pk)[:4]

    return render(
        request,
        "services/detail.html",
        {"service": service, "related_services": related},
    )
