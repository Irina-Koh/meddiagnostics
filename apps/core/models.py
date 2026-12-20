"""Editable site content and feedback messages."""

from django.db import models
from django.utils.translation import gettext_lazy as _


class SiteSettings(models.Model):
    """Singleton with texts and contacts edited from the Django admin."""

    site_name = models.CharField(
        _("Название компании"), max_length=150, default="МедДиагностика"
    )
    tagline = models.CharField(
        _("Краткий слоган"), max_length=200, default="Здоровье начинается с точности"
    )
    hero_title = models.CharField(
        _("Заголовок на главной"),
        max_length=250,
        default="Точная диагностика — уверенность в завтрашнем дне",
    )
    hero_description = models.TextField(
        _("Описание на главной"),
        default=(
            "Современная лаборатория и диагностический центр: более 50 исследований, "
            "опытные врачи и результат, которому можно доверять."
        ),
    )
    history_text = models.TextField(
        _("История компании"),
        default=(
            "Наша история началась в 2011 году с небольшой лаборатории и команды "
            "из трёх специалистов. Сегодня это современный диагностический центр, "
            "куда ежегодно обращаются тысячи пациентов."
        ),
    )
    mission_text = models.TextField(
        _("Миссия"),
        default=(
            "Делать качественную диагностику доступной: внедрять современные "
            "технологии, соблюдать медицинские стандарты и относиться к каждому "
            "пациенту с вниманием."
        ),
    )
    about_text = models.TextField(
        _("Описание компании на главной"),
        default=(
            "МедДиагностика — сеть диагностических центров, где объединяются "
            "лабораторные исследования, инструментальная диагностика и консультации "
            "врачей. Мы помогаем выявить заболевания на ранней стадии и начать "
            "лечение вовремя."
        ),
    )
    address = models.CharField(
        _("Адрес"),
        max_length=300,
        default="Москва, ул. Медицинская, 12, корп. 1",
    )
    phone_primary = models.CharField(
        _("Основной телефон"), max_length=50, default="+7 (495) 123-45-67"
    )
    phone_secondary = models.CharField(
        _("Дополнительный телефон"), max_length=50, default="+7 (495) 123-45-68"
    )
    email = models.EmailField(_("Email"), default="info@meddiagnostics.ru")
    working_hours = models.CharField(
        _("Часы работы"),
        max_length=200,
        default="Пн–Сб: 08:00–20:00, Вс: выходной",
    )
    map_embed_url = models.TextField(
        _("Ссылка для встроенной карты"),
        blank=True,
        default=(
            "https://www.openstreetmap.org/export/embed.html?"
            "bbox=37.55%2C55.70%2C37.68%2C55.80&layer=mapnik&marker=55.7558%2C37.6173"
        ),
    )
    years_of_experience = models.PositiveIntegerField(
        _("Лет работы"), default=15
    )
    patients_count = models.CharField(
        _("Обслужено пациентов"), max_length=50, default="100 000+"
    )
    hero_image = models.ImageField(
        _("Изображение на главной"), upload_to="site/%Y/%m/", blank=True
    )

    class Meta:
        verbose_name = _("Настройки сайта")
        verbose_name_plural = _("Настройки сайта")

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Return the single settings object, creating it when necessary."""
        obj, _created = cls.objects.get_or_create(pk=1)
        return obj


class ContactMessage(models.Model):
    """A feedback message sent from the website."""

    name = models.CharField(_("Имя"), max_length=150)
    email = models.EmailField(_("Email"))
    phone = models.CharField(_("Телефон"), max_length=30, blank=True)
    subject = models.CharField(_("Тема"), max_length=200, blank=True)
    message = models.TextField(_("Сообщение"))
    created_at = models.DateTimeField(_("Дата"), auto_now_add=True)
    is_processed = models.BooleanField(_("Обработано"), default=False)

    class Meta:
        verbose_name = _("Сообщение с сайта")
        verbose_name_plural = _("Сообщения с сайта")
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.name}: {self.subject or self.message[:40]}"
