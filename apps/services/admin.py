"""Admin configuration for services."""

from django.contrib import admin

from .models import Service, ServiceCategory


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "is_active", "service_count")
    list_editable = ("order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")

    @admin.display(description="Услуг")
    def service_count(self, obj):
        return obj.services.count()


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "duration_minutes",
        "is_popular",
        "is_active",
        "order",
    )
    list_editable = ("price", "duration_minutes", "is_popular", "is_active", "order")
    list_filter = ("category", "is_popular", "is_active")
    search_fields = ("name", "short_description", "description")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        (
            "Основное",
            {
                "fields": (
                    "category",
                    "name",
                    "slug",
                    "short_description",
                    "description",
                    "icon",
                )
            },
        ),
        (
            "Стоимость и проведение",
            {
                "fields": (
                    "price",
                    "duration_minutes",
                    "preparation",
                    "is_popular",
                    "is_active",
                    "order",
                )
            },
        ),
    )
