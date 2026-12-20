"""Models for service categories and medical services."""

from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class ServiceCategory(models.Model):
    """A group of related diagnostic services."""

    name = models.CharField(_("Название"), max_length=150)
    slug = models.SlugField(_("Слаг"), max_length=150, unique=True)
    description = models.TextField(_("Описание"), blank=True)
    icon = models.CharField(
        _("Иконка"),
        max_length=50,
        default="icon-heart",
        help_text="Название SVG-символа из templates/includes/icons.html",
    )
    order = models.PositiveIntegerField(_("Порядок"), default=0)
    is_active = models.BooleanField(_("Показывать на сайте"), default=True)

    class Meta:
        verbose_name = _("Категория услуг")
        verbose_name_plural = _("Категории услуг")
        ordering = ("order", "name")

    def __str__(self):
        return self.name


class Service(models.Model):
    """A single diagnostic service with price and description."""

    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name=_("Категория"),
    )
    name = models.CharField(_("Название"), max_length=200)
    slug = models.SlugField(_("Слаг"), max_length=200, unique=True)
    short_description = models.CharField(
        _("Краткое описание"), max_length=300, blank=True
    )
    description = models.TextField(_("Подробное описание"), blank=True)
    preparation = models.TextField(_("Подготовка к исследованию"), blank=True)
    price = models.DecimalField(
        _("Цена, ₽"), max_digits=10, decimal_places=2, default=0
    )
    duration_minutes = models.PositiveIntegerField(
        _("Длительность, мин"), default=30
    )
    icon = models.CharField(
        _("Иконка"), max_length=50, default="icon-heart"
    )
    is_popular = models.BooleanField(_("Популярная услуга"), default=False)
    is_active = models.BooleanField(_("Показывать на сайте"), default=True)
    order = models.PositiveIntegerField(_("Порядок"), default=0)

    class Meta:
        verbose_name = _("Услуга")
        verbose_name_plural = _("Услуги")
        ordering = ("order", "name")

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("services:detail", args=[self.slug])

    @property
    def formatted_price(self):
        return f"{int(self.price):,} ₽".replace(",", " ")
