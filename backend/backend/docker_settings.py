"""Isolated, local-only Docker demo configuration. Not a production profile."""
import os

# Docker defaults; .env.docker can override these through Compose env_file.
os.environ.setdefault('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')
os.environ.setdefault('FRONTEND_URL', 'http://localhost:8080')
os.environ.setdefault('DEFAULT_FROM_EMAIL', 'Clinic Demo <no-reply@example.invalid>')

from .settings import *  # noqa: F403

# Explicit opt-in for the demo initialization job, even with DEBUG disabled.
ALLOW_DEMO_SEED = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'backend']
CSRF_TRUSTED_ORIGINS = ['http://localhost:8080', 'http://127.0.0.1:8080']
STATIC_URL = '/static/'
STATIC_ROOT = '/app/staticfiles'
