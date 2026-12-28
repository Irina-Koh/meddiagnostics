"""Models for appointments and diagnostic results."""

from datetime import time as time_object

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.about.models import Doctor
from apps.services.models import Service

RESULT_MAX_FILE_SIZE = 10 * 1024 * 1024
RESULT_ALLOWED_EXTENSIONS = (
    "pdf",
    "png",
    "jpg",
    "jpeg",
    "txt",
    "doc",
    "docx",
)


def validate_result_file_size(file):
    """Limit uploaded diagnostic result files to 10 MB."""
    if file.size > RESULT_MAX_FILE_SIZE:
        raise ValidationError("Размер файла не должен превышать 10 МБ.")


class Appointment(models.Model):
    """A patient's booking for a diagnostic service."""

    class Status(models.TextChoices):
        NEW = "new", _("Новая")
        CONFIRMED = "confirmed", _("Подтверждена")
        COMPLETED = "completed", _("Выполнена")
        CANCELLED = "cancelled", _("Отменена")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name=_("Пациент"),
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="appointments",
        verbose_name=_("Услуга"),
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="appointments",
        verbose_name=_("Врач"),
    )
    date = models.DateField(_("Дата приёма"))
    time = models.TimeField(_("Время приёма"))
    status = models.CharField(
        _("Статус"),
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )
    notes = models.TextField(_("Комментарий"), blank=True)
    created_at = models.DateTimeField(_("Создана"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Обновлена"), auto_now=True)

    class Meta:
        verbose_name = _("Запись на приём")
        verbose_name_plural = _("Записи на приём")
        ordering = ("-date", "-time")
        indexes = [
            models.Index(fields=["date", "status"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "date", "time"],
                condition=~models.Q(status="cancelled"),
                name="unique_active_patient_slot",
            ),
            models.UniqueConstraint(
                fields=["doctor", "date", "time"],
                condition=models.Q(doctor__isnull=False)
                & ~models.Q(status="cancelled"),
                name="unique_active_doctor_slot",
            ),
        ]

    def __str__(self):
        return f"{self.user} — {self.service} ({self.date:%d.%m.%Y} {self.time:%H:%M})"

    def clean(self):
        """Validate opening hours and double bookings."""
        errors = {}
        today = timezone.localdate()
        is_active = self.status not in {
            self.Status.COMPLETED,
            self.Status.CANCELLED,
        }

        if is_active:
            if self.date and self.date < today:
                errors["date"] = "Нельзя записаться на прошедшую дату."
            if self.date == today and self.time:
                if self.time <= timezone.localtime().time():
                    errors["time"] = "Выберите время позже текущего."
        if self.time and not (
            time_object(8, 0) <= self.time < time_object(20, 0)
        ):
            errors["time"] = "Приём работает с 08:00 до 20:00."

        if self.user_id and self.date and self.time:
            active = Appointment.objects.filter(
                date=self.date, time=self.time
            ).exclude(status=self.Status.CANCELLED)
            active = active.exclude(pk=self.pk)
            if active.filter(user=self.user).exists():
                errors.setdefault("time", "Вы уже записаны на это время.")
            if self.doctor_id and active.filter(doctor=self.doctor).exists():
                errors.setdefault("time", "Этот врач уже занят в выбранное время.")

        if errors:
            raise ValidationError(errors)


class DiagnosticResult(models.Model):
    """A diagnostic result uploaded by a doctor or administrator."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="results",
        verbose_name=_("Пациент"),
    )
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="results",
        verbose_name=_("Запись на приём"),
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="results",
        verbose_name=_("Врач"),
    )
    title = models.CharField(_("Название исследования"), max_length=200)
    description = models.TextField(_("Заключение"), blank=True)
    file = models.FileField(
        _("Файл результата"),
        upload_to="results/%Y/%m/",
        blank=True,
        validators=[
            FileExtensionValidator(allowed_extensions=RESULT_ALLOWED_EXTENSIONS),
            validate_result_file_size,
        ],
    )
    is_published = models.BooleanField(_("Опубликовано"), default=True)
    created_at = models.DateTimeField(_("Дата публикации"), auto_now_add=True)

    class Meta:
        verbose_name = _("Результат диагностики")
        verbose_name_plural = _("Результаты диагностики")
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.title} — {self.user}"
