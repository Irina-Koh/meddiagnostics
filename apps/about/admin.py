"""Admin configuration for company content."""

from django.contrib import admin

from .models import Doctor, Milestone, Value


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "position",
        "specialization",
        "experience_years",
        "order",
        "is_active",
    )
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("full_name", "position", "specialization", "bio")


@admin.register(Value)
class ValueAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("title", "description")


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ("year", "title", "order", "is_active")
    list_editable = ("order", "is_active")
    search_fields = ("year", "title", "description")
