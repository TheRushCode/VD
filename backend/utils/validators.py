import re
from urllib.parse import urlparse


class ValidationError(ValueError):
    pass


DOWNLOAD_ID_RE = re.compile(r"^[a-f0-9-]{36}$")


def validate_url(url):
    if not url:
        raise ValidationError("Please provide a video URL.")

    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValidationError("URL must start with http:// or https://.")
    if not parsed.netloc or "." not in parsed.netloc:
        raise ValidationError("Please enter a valid website URL.")

    return url


def validate_download_id(download_id):
    if not DOWNLOAD_ID_RE.match(download_id or ""):
        raise ValidationError("Invalid download id.")
    return download_id
