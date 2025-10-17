from .settings import *   # reaproveita tudo do settings base
import os
from pathlib import Path
import dj_database_url

# -------- Básico --------
DEBUG = False
SECRET_KEY = os.environ["SECRET_KEY"]  # defina no Heroku
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "*.herokuapp.com").split(",")
CSRF_TRUSTED_ORIGINS = os.environ.get(
    "CSRF_TRUSTED_ORIGINS",
    ""
).split(",") or [f"https://{h}" for h in ALLOWED_HOSTS if h != "*"]

# -------- DB (Heroku Postgres) --------
DATABASES = {
    "default": dj_database_url.parse(
        os.environ["DATABASE_URL"], conn_max_age=600, ssl_require=False
    )
}

# -------- Segurança e proxy --------
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True

SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_REFERRER_POLICY = "same-origin"

# -------- DRF Produção --------
REST_FRAMEWORK.update({
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],  # desliga Browsable API em prod
    # throttling já definido no base; ajuste aqui se quiser diferente
})

# -------- Static & Media --------
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_ROOT = BASE_DIR / "mediafiles"

# Django 5: configure STORAGES (WhiteNoise)
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# -------- Logs para stdout --------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
