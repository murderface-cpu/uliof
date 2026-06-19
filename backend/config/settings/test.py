"""Test settings — extends base. Uses in-memory SQLite, locmem cache, no celery."""
from .base import *  # noqa

DEBUG = False
SECRET_KEY = "test-key-not-for-prod-12345678901234567890"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "haki-yetu-test",
    }
}
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
THROTTLE_CLASSES = ()  # disable throttling in tests
