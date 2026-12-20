"""Models for the company story, values and doctors."""

from django.db import models
from django.utils.translation import gettext_lazy as _


class Doctor(models.Model):
    """A member of the medical team."""

    full_name = models.CharField(_("ФИО"), max_length=200)
    position = models.CharField(_("Должность"), max_length=200)
    specialization = models.CharField(_("Специализация"), max_length=200)
    experience_years = models.PositiveIntegerField(_("Стаж, лет"), default=1)
    bio = models.TextField(_("О враче"), blank=True)
    photo = models.ImageField(
        _("Фотография"), upload_to="doctors/%Y/%m/", blank=True
    )
    order = models.PositiveIntegerField(_("Порядок"), default=0)
    is_active = models.BooleanField(_("Показывать на сайте"), default=True)

    class Meta:
        verbose_name = _("Врач")
        verbose_name_plural = _("Врачи")
        ordering = ("order", "full_name")

    def __str__(self):
        return self.full_name


class Value(models.Model):
    """A company value shown on the about page."""

    title = models.CharField(_("Название"), max_length=150)
    description = models.TextField(_("Описание"), blank=True)
    icon = models.CharField(_("Иконка"), max_length=50, default="icon-check")
    order = models.PositiveIntegerField(_("Порядок"), default=0)
    is_active = models.BooleanField(_("Показывать на сайте"), default=True)

    class Meta:
        verbose_name = _("Ценность компании")
        verbose_name_plural = _("Ценности компании")
        ordering = ("order", "title")

    def __str__(self):
        return self.title


class Milestone(models.Model):
    """An important event in the company history."""

    year = models.CharField(_("Год"), max_length=20)
    title = models.CharField(_("Событие"), max_length=200)
    description = models.TextField(_("Описание"), blank=True)
    order = models.PositiveIntegerField(_("Порядок"), default=0)
    is_active = models.BooleanField(_("Показывать на сайте"), default=True)

    class Meta:
        verbose_name = _("Веха истории")
        verbose_name_plural = _("Вехи истории")
        ordering = ("order", "year")

    def __str__(self):
        return f"{self.year} — {self.title}"
