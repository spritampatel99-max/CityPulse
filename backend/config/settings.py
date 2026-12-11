"""CityPulse Django settings. Env-driven; no secrets in source. MySQL primary."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# Repo root (holds /config/api-keys.env). BASE_DIR is /backend.
REPO_ROOT = BASE_DIR.parent


_PLACEHOLDERS = {
    "",
    "change-me",
    "change-me-to-a-long-random-string",
    "change-me-to-a-long-random-value",
    "your-key-here",
    "your-api-key-here",
    "xxx",
}


def _load_env_file(path, override=False):
    """Load KEY=VALUE lines from an env file.

    override=False: never clobber variables already exported by the
    environment/container - safe for production.
    override=True: file values win over unset/placeholder env vars, but a
    real (non-placeholder) env var still wins. Placeholder values in the file
    are never forced over an existing value.
    """
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key, value = key.strip(), value.strip()
                if not key:
                    continue
                if override:
                    # never force a placeholder from the file
                    if value.strip() in _PLACEHOLDERS:
                        os.environ.setdefault(key, value)
                        continue
                    current = os.environ.get(key)
                    # real (non-placeholder) env vars still win; only fill missing/placeholder
                    if current is None or current.strip() in _PLACEHOLDERS:
                        os.environ[key] = value
                    # else: keep the real exported value
                else:
                    os.environ.setdefault(key, value)
    except FileNotFoundError:
        pass


# Load order (later files override only missing/placeholder values):
# 1) backend/.env                    (legacy/local)
# 2) config/api-keys.env             (DEFAULT holder - paste keys here)
# 3) config/api-keys.local.env       (real secrets, gitignored) - recommended
# 4) CITYPULSE_KEYS_FILE / CITYPULSE_CONFIG_DIR (optional explicit path)
_config_candidates = [
    (BASE_DIR / ".env", False),
    (REPO_ROOT / "config" / "api-keys.env", True),
    (REPO_ROOT / "config" / "api-keys.local.env", True),
    (Path.cwd() / "config" / "api-keys.env", True),
    (Path.cwd() / "config" / "api-keys.local.env", True),
]
_explicit = os.environ.get("CITYPULSE_KEYS_FILE")
if _explicit:
    _config_candidates.append((Path(_explicit), True))
_config_dir = os.environ.get("CITYPULSE_CONFIG_DIR")
if _config_dir:
    _config_candidates.append((Path(_config_dir) / "api-keys.env", True))
    _config_candidates.append((Path(_config_dir) / "api-keys.local.env", True))
_seen = set()
for _env_path, _override in _config_candidates:
    try:
        _key = str(_env_path.resolve())
    except Exception:
        _key = str(_env_path)
    if _key in _seen:
        continue
    _seen.add(_key)
    _load_env_file(_env_path, override=_override)


def env(name, default=None):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return str(env(name, str(default))).lower() in {"1", "true", "yes", "on"}


def env_list(name, default=""):
    raw = env(name, default)
    return [x.strip() for x in raw.split(",") if x.strip()]


SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = env_bool("DJANGO_DEBUG", False)
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "insecure-dev-only-change-me"
    else:
        from django.core.exceptions import ImproperlyConfigured

        raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set when DJANGO_DEBUG is false.")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

INSTALLED_APPS = ["django_prometheus", "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles", "rest_framework", "django_filters", "corsheaders", "drf_spectacular", "apps.accounts", "apps.cities", "apps.environment", "apps.transport", "apps.complaints", "apps.events", "apps.notifications", "apps.emergency", "apps.providers", "apps.audit", "apps.core", "apps.analytics", "apps.ai"]

MIDDLEWARE = ["django_prometheus.middleware.PrometheusBeforeMiddleware", "django.middleware.security.SecurityMiddleware", "whitenoise.middleware.WhiteNoiseMiddleware", "corsheaders.middleware.CorsMiddleware", "django.contrib.sessions.middleware.SessionMiddleware", "django.middleware.common.CommonMiddleware", "django.middleware.csrf.CsrfViewMiddleware", "django.contrib.auth.middleware.AuthenticationMiddleware", "django.contrib.messages.middleware.MessageMiddleware", "django.middleware.clickjacking.XFrameOptionsMiddleware", "apps.audit.middleware.RequestContextMiddleware", "django_prometheus.middleware.PrometheusAfterMiddleware"]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [], "APP_DIRS": True, "OPTIONS": {"context_processors": ["django.template.context_processors.debug", "django.template.context_processors.request", "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages"]}}]

if env("DB_ENGINE", "mysql").lower() == "sqlite":
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": env("DB_NAME", ":memory:")}}
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.mysql", "NAME": env("DB_NAME", "citypulse"), "USER": env("DB_USER", "citypulse"), "PASSWORD": env("DB_PASSWORD", ""), "HOST": env("DB_HOST", "127.0.0.1"), "PORT": env("DB_PORT", "3306"), "OPTIONS": {"charset": "utf8mb4", "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"}, "CONN_MAX_AGE": 60}}

AUTH_USER_MODEL = "accounts.User"
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"}, {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}}, {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"}, {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"}]
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher", "django.contrib.auth.hashers.PBKDF2PasswordHasher"]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", False)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 0 if DEBUG else 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
X_FRAME_OPTIONS = "DENY"

CORS_ALLOWED_ORIGINS = env_list("DJANGO_CORS_ALLOWED_ORIGINS", "http://localhost:3000")
CORS_ALLOW_CREDENTIALS = True
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "http://localhost:3000")

FRONTEND_BASE_URL = env("FRONTEND_BASE_URL", "http://localhost:3000")
EMAIL_BACKEND = env("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", "")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "CityPulse <no-reply@localhost>")

REDIS_URL = (env("REDIS_URL") or "").strip()
_REDIS_DISABLED = REDIS_URL.lower() in {"", "none", "disabled", "false", "0", "locmem"}
if not _REDIS_DISABLED:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.redis.RedisCache", "LOCATION": REDIS_URL}}
else:
    CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

REST_FRAMEWORK = {"DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"], "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticatedOrReadOnly"], "DEFAULT_PAGINATION_CLASS": "apps.core.pagination.StandardPagination", "PAGE_SIZE": 25, "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend", "rest_framework.filters.SearchFilter", "rest_framework.filters.OrderingFilter"], "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema", "EXCEPTION_HANDLER": "apps.core.exceptions.standard_exception_handler", "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.AnonRateThrottle", "rest_framework.throttling.UserRateThrottle"], "DEFAULT_THROTTLE_RATES": {"anon": "120/min", "user": "300/min", "login": "10/min", "ai": "30/hour"}, "ORDERING_PARAM": "sort"}

SPECTACULAR_SETTINGS = {"TITLE": "CityPulse API", "VERSION": "1.0.0", "SERVE_INCLUDE_SCHEMA": False}

CELERY_BROKER_URL = env("CELERY_BROKER_URL", "redis://127.0.0.1:6379/1")
CELERY_RESULT_BACKEND = env("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/2")
CELERY_TASK_ACKS_LATE = True
CELERY_TASK_TIME_LIMIT = 300
