from app.normalization.exceptions import InvalidURLError
from app.normalization.normalizer import normalize_url

__all__ = [
    "normalize_url",
    "InvalidURLError",
]