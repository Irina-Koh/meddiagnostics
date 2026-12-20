"""Create the single SiteSettings row used by all pages."""

from django.db import migrations


def create_default_settings(apps, schema_editor):
    site_settings = apps.get_model("core", "SiteSettings")
    site_settings.objects.get_or_create(pk=1)


def noop(apps, schema_editor):
    """Nothing to undo: the row is harmless when rolling back."""


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_default_settings, noop),
    ]
