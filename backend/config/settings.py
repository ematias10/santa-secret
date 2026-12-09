"""Configuración de Django para el proyecto Santa Secret."""
import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-santa-secret-dev-key-change-in-production-2026",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() in ("true", "1", "yes")

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,backend,0.0.0.0"
    ).split(",")
    if host.strip()
]

# Definición de aplicaciones (Unfold debe ir antes de django.contrib.admin)
INSTALLED_APPS = [
    "unfold",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Librerías de terceros
    "corsheaders",
    "rest_framework",
    "rest_framework_simplejwt",
    # Aplicaciones locales
    "users",
    "groups",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Base de datos (soporta DATABASE_URL de Railway, variables POSTGRES_* en Docker o SQLite local)
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
DB_ENGINE = os.environ.get("DB_ENGINE", "django.db.backends.postgresql")
if DATABASE_URL:
    parsed_db = urlparse(DATABASE_URL)
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parsed_db.path.lstrip("/"),
            "USER": parsed_db.username or "",
            "PASSWORD": parsed_db.password or "",
            "HOST": parsed_db.hostname or "",
            "PORT": str(parsed_db.port or 5432),
        }
    }
elif DB_ENGINE == "django.db.backends.sqlite3":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "santa_secret_db"),
            "USER": os.environ.get("POSTGRES_USER", "santa_user"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "santa_password"),
            "HOST": os.environ.get("POSTGRES_HOST", "db"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }

AUTH_USER_MODEL = "users.User"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internacionalización en Español
LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Configuración de Django REST Framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "users.authentication.CookiesJWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_THROTTLE_RATES": {
        "phone_login": os.environ.get("PHONE_LOGIN_RATE", "10/min"),
        "magic_login": os.environ.get("MAGIC_LOGIN_RATE", "30/min"),
    },
}

# URL pública del frontend usada en los links personales de WhatsApp (ej: https://amigo.midominio.cl)
FRONTEND_BASE_URL = os.environ.get("FRONTEND_BASE_URL", "").rstrip("/")

# Detrás de Caddy (proxy inverso con HTTPS) en producción
if os.environ.get("DJANGO_BEHIND_PROXY", "False").lower() in ("true", "1", "yes"):
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    USE_X_FORWARDED_HOST = True
    NUM_PROXIES = 1
    REST_FRAMEWORK["NUM_PROXIES"] = 1

# Configuración de JWT y Cookies HttpOnly
JWT_COOKIE_SECURE = os.environ.get("JWT_COOKIE_SECURE", "False").lower() in (
    "true",
    "1",
    "yes",
)
JWT_COOKIE_SAMESITE = os.environ.get("JWT_COOKIE_SAMESITE", "Lax")
JWT_ACCESS_COOKIE_NAME = "access_token"
JWT_REFRESH_COOKIE_NAME = "refresh_token"
JWT_REFRESH_COOKIE_PATH = "/api/v1/auth/refresh/"
JWT_ACCESS_MAX_AGE = 900  # 15 minutos
JWT_REFRESH_MAX_AGE = 604800  # 7 días

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(seconds=JWT_ACCESS_MAX_AGE),
    "REFRESH_TOKEN_LIFETIME": timedelta(seconds=JWT_REFRESH_MAX_AGE),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "public_id",
    "USER_ID_CLAIM": "user_public_id",
}

# Configuración de CORS y CSRF
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = DEBUG  # En modo desarrollo permite la IP local de tu celular
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:3045,http://127.0.0.1:3045,http://localhost:3000,https://localhost",
    ).split(",")
    if origin.strip()
]

# Permitir orígenes dinámicos locales (ej: http://192.168.*.*:3045)
CORS_ALLOWED_ORIGIN_REGEXES = [
    r"^http://192\.168\.\d{1,3}\.\d{1,3}:3045$",
    r"^http://172\.\d{1,3}\.\d{1,3}\.\d{1,3}:3045$",
    r"^http://10\.\d{1,3}\.\d{1,3}\.\d{1,3}:3045$",
]

CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS + [
    f"http://{host.strip()}:3045" for host in ALLOWED_HOSTS if host.strip() not in ("0.0.0.0", "backend", "*")
]
CSRF_TRUSTED_ORIGIN_REGEXES = CORS_ALLOWED_ORIGIN_REGEXES
CSRF_COOKIE_HTTPONLY = False  # Permite que Nuxt lea la cookie csrftoken para enviarla en X-CSRFToken
CSRF_COOKIE_SAMESITE = JWT_COOKIE_SAMESITE
CSRF_COOKIE_SECURE = JWT_COOKIE_SECURE

# Configuración de Django Unfold para panel administrativo moderno
UNFOLD = {
    "SITE_TITLE": "Amigo Secreto Admin",
    "SITE_HEADER": "Panel de Administración - Amigo Secreto",
    "SITE_SYMBOL": "redeem",
}

