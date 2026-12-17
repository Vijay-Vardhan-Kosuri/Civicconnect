"""Development settings for CivicConnect."""

import os

from .base import *  # noqa: F403, F401

DEBUG = True

if os.environ.get("USE_SQLITE_DEV", "False").lower() in ("true", "1"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
        }
    }

# Use InMemoryChannelLayer in local dev if Redis is not running
if os.environ.get("USE_IN_MEMORY_CHANNELS", "True").lower() in ("true", "1"):
    CHANNEL_LAYERS = {
        "default": {
            "BACKEND": "channels.layers.InMemoryChannelLayer",
        }
    }

CELERY_TASK_ALWAYS_EAGER = os.environ.get("CELERY_TASK_ALWAYS_EAGER", "True").lower() in (
    "true",
    "1",
)
