"""Perfil HTTPS para una presentación temporal con SQLite en Render Free."""
import os
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured


def https_origin(value):
    url = urlsplit(value.strip())
    if (url.scheme != 'https' or not url.hostname or url.username or url.password
            or url.path not in ('', '/') or url.query or url.fragment):
        raise ImproperlyConfigured('Configura una URL HTTPS sin rutas.')
    return f'https://{url.netloc}'


if len(os.environ.get('DJANGO_SECRET_KEY', '')) < 32:
    raise ImproperlyConfigured('DJANGO_SECRET_KEY debe tener al menos 32 caracteres.')

render_origin = https_origin(os.environ.get('RENDER_EXTERNAL_URL', ''))
public_origin = https_origin(os.environ.get('DJANGO_PUBLIC_ORIGIN') or render_origin)

from .settings import *  # noqa: E402,F403

DEBUG = False
PUBLIC_ORIGIN = public_origin
ALLOWED_HOSTS = list(dict.fromkeys(urlsplit(x).hostname for x in (render_origin, public_origin)))
CSRF_TRUSTED_ORIGINS = list(dict.fromkeys((render_origin, public_origin)))
DATABASES = {'default': {
    'ENGINE': 'django.db.backends.sqlite3',
    'NAME': BASE_DIR / 'db.sqlite3',
    'OPTIONS': {'transaction_mode': 'IMMEDIATE', 'timeout': 20},
}}
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r'^salud/$']
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_HSTS_SECONDS = 86400
SECURE_REFERRER_POLICY = 'same-origin'
