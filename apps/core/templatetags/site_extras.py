"""Small helpers used in templates."""

from django import template

register = template.Library()


@register.filter
def initials(full_name):
    """Return initials for a Russian-style full name."""
    parts = (full_name or "").split()
    if not parts:
        return "?"
    return "".join(part[0] for part in parts[:2]).upper()
