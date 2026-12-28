"""Admin configuration for appointments and results."""

from django.contrib import admin, messages
from django.core.exceptions import ValidationError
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

    def _apply_status(self, request, queryset, status, skip_cancelled=False):
        """Change status with full validation, reporting invalid rows."""
        if skip_cancelled:
            queryset = queryset.exclude(status=Appointment.Status.CANCELLED)
        updated = 0
        for appointment in queryset:
            appointment.status = status
            try:
                appointment.full_clean()
            except ValidationError as exc:
                self.message_user(
                    request,
                    f"Запись #{appointment.pk}: {'; '.join(exc.messages)}",
                    level=messages.ERROR,
                )
                continue
            appointment.save()
            updated += 1
        if updated:
            self.message_user(request, f"Обновлено записей: {updated}.")

    @admin.action(description=_("Подтвердить выбранные записи"))
    def mark_confirmed(self, request, queryset):
        self._apply_status(
            request, queryset, Appointment.Status.CONFIRMED, skip_cancelled=True
        )

    @admin.action(description=_("Отметить как выполненные"))
    def mark_completed(self, request, queryset):
        self._apply_status(
            request, queryset, Appointment.Status.COMPLETED, skip_cancelled=True
        )

    @admin.action(description=_("Отменить выбранные записи"))
    def mark_cancelled(self, request, queryset):
        self._apply_status(request, queryset, Appointment.Status.CANCELLED)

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
