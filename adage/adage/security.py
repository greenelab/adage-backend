"""Validate release configuration before accepting requests."""
from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key


def runtime_settings(config, environ):
    debug = config.get("debug", False)
    if not isinstance(debug, bool):
        raise ImproperlyConfigured("debug must be a YAML boolean")
    key = environ.get("ADAGE_SECRET_KEY", config.get("secret_key"))
    hosts = config.get("allowed_hosts", [])
    if not isinstance(hosts, list) or not all(isinstance(h, str) for h in hosts):
        raise ImproperlyConfigured("allowed_hosts must be a list of host names")
    if debug:
        return True, key or get_random_secret_key(), hosts
    if (not isinstance(key, str) or len(key) < 50 or len(set(key)) < 5
            or key.startswith("django-insecure-")):
        raise ImproperlyConfigured("Provide a randomly generated production secret key")
    if not hosts or any(not h.strip() or "*" in h or h.startswith(".") for h in hosts):
        raise ImproperlyConfigured("Provide explicit production allowed_hosts")
    return False, key, hosts
