"""Global template context for editable site settings."""

from django.db.utils import Error

from .models import SiteSettings


def site_settings(request):
    """Expose the singleton settings object to every template."""
    del request
    try:
        return {"site": SiteSettings.load()}
    except Error:
        # The database may not be migrated yet (for example during checks).
        return {"site": None}
