import re
import unicodedata

_NON_ALNUM = re.compile(r"[^a-z0-9]+")


def slugify(title: str) -> str:
    """Convert an article title into a lowercase ASCII URL slug."""
    if not isinstance(title, str):
        raise TypeError("title must be a str")
    normalized = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode("ascii")
    slug = _NON_ALNUM.sub("-", normalized.lower()).strip("-")
    if not slug:
        raise ValueError("title must contain at least one ASCII alphanumeric character")
    return slug
