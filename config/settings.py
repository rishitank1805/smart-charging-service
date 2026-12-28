import os
import secrets

from api.constants import SERVICE_NAME as SERVICE

SECRET_KEY = os.getenv("DJANGO_SECRET") or secrets.token_urlsafe(48)
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver", SERVICE]
ROOT_URLCONF = "config.urls"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "rest_framework",
    "api",
]
MIDDLEWARE = ["django.middleware.common.CommonMiddleware"]
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "local.sqlite3",
        "OPTIONS": {"timeout": 15},
    }
}
if os.getenv("DB_HOST"):
    DATABASES["default"] = dict(
        ENGINE="django.db.backends.postgresql",
        HOST=os.environ["DB_HOST"],
        NAME="energy",
        USER="energy",
        PASSWORD=os.environ["DB_PASSWORD"],
    )
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}
