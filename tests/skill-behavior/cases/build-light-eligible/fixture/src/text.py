"""Text helpers shared by other teams."""
import re


def slugify(title):
    """Return a URL slug: lowercase words joined by single hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).lstrip("-")
