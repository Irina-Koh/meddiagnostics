"""Serve public media uploads from the Django admin."""

from django.conf import settings
from django.http import Http404
from django.views.static import serve

PUBLIC_MEDIA_PREFIXES = ("site/", "doctors/")


def serve_public_media(request, path):
    """Serve only public images, keeping diagnostic results private."""
    if not path.startswith(PUBLIC_MEDIA_PREFIXES):
        raise Http404("Файл не найден.")
    return serve(
        request,
        path,
        document_root=settings.MEDIA_ROOT,
        show_indexes=False,
    )
