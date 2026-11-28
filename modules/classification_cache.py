# SOLVERA PRIVACY SAFE CACHE
# Sensitive classification caching is disabled.
# This prevents cross-employee reuse of extracted data.

CACHE_ENABLED = False


def make_cache_key(file_bytes, model_name):
    """Retained for interface compatibility."""
    return None


def get_cached_classification(file_bytes, model_name):
    """Never return stored customer classification data."""
    return None


def save_classification(file_bytes, model_name, result):
    """Do not store sensitive classification results."""
    return False


def clear_classification_cache():
    """No persistent classification cache to clear."""
    return None


def cache_size():
    return 0
