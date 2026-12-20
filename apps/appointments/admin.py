"""Admin configuration for appointments and results."""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Appointment, DiagnosticResult


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "service",
        "doctor",
        "date",
        "time",
        "status",
        "created_at",
    )
    list_filter = ("status", "date", "service", "doctor")
    search_fields = (
        "user__email",
        "user__first_name",
        "user__last_name",
        "service__name",
    )
    date_hierarchy = "date"
    autocomplete_fields = ("user", "service", "doctor")
    list_per_page = 25

    @admin.action(description=_("Подтвердить выбранные записи"))
    def mark_confirmed(self, request, queryset):
        queryset.exclude(status=Appointment.Status.CANCELLED).update(
            status=Appointment.Status.CONFIRMED
        )
        self.message_user(request, "Выбранные записи подтверждены.")

    @admin.action(description=_("Отметить как выполненные"))
    def mark_completed(self, request, queryset):
        queryset.exclude(status=Appointment.Status.CANCELLED).update(
            status=Appointment.Status.COMPLETED
        )
        self.message_user(request, "Выбранные записи отмечены как выполненные.")

    @admin.action(description=_("Отменить выбранные записи"))
    def mark_cancelled(self, request, queryset):
        queryset.update(status=Appointment.Status.CANCELLED)
        self.message_user(request, "Выбранные записи отменены.")

    actions = ("mark_confirmed", "mark_completed", "mark_cancelled")


@admin.register(DiagnosticResult)
class DiagnosticResultAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "user",
        "doctor",
        "is_published",
        "created_at",
    )
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "description", "user__email")
    autocomplete_fields = ("user", "doctor")

    @admin.action(description=_("Опубликовать выбранные результаты"))
    def publish(self, request, queryset):
        queryset.update(is_published=True)
        self.message_user(request, "Результаты опубликованы.")

    @admin.action(description=_("Снять с публикации"))
    def unpublish(self, request, queryset):
        queryset.update(is_published=False)
        self.message_user(request, "Результаты скрыты от пациентов.")

    actions = ("publish", "unpublish")
