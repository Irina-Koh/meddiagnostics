"""Admin configuration for editable content and feedback."""

from django.contrib import admin
from django.shortcuts import redirect

from .models import ContactMessage, SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Single-page admin for the site texts and contacts."""

    fieldsets = (
        (
            "Главная страница",
            {
                "fields": (
                    "site_name",
                    "tagline",
                    "hero_title",
                    "hero_description",
                    "hero_image",
                    "about_text",
                    "years_of_experience",
                    "patients_count",
                )
            },
        ),
        (
            "О компании",
            {"fields": ("history_text", "mission_text")},
        ),
        (
            "Контакты",
            {
                "fields": (
                    "address",
                    "phone_primary",
                    "phone_secondary",
                    "email",
                    "working_hours",
                    "map_embed_url",
                )
            },
        ),
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        return super().get_queryset(request).filter(pk=1)

    def changelist_view(self, request, extra_context=None):
        return redirect("admin:core_sitesettings_change", 1)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "is_processed")
    list_filter = ("is_processed", "created_at")
    search_fields = ("name", "email", "subject", "message")
    list_editable = ("is_processed",)
    readonly_fields = ("created_at",)

    @admin.action(description="Отметить как обработанные")
    def mark_processed(self, request, queryset):
        queryset.update(is_processed=True)
        self.message_user(request, "Сообщения отмечены как обработанные.")

    actions = ("mark_processed",)
