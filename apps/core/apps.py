"""Application configuration for the main site content."""

from django.apps import AppConfig
from django.contrib import admin
from django.utils.translation import gettext_lazy as _


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = _("Контент сайта")

    def ready(self):
        admin.site.site_header = "МедДиагностика — администрирование"
        admin.site.site_title = "МедДиагностика"
        admin.site.index_title = "Управление сайтом и записями пациентов"
