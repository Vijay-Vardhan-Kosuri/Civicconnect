"""Celery configuration for CivicConnect background processing."""

import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("civicconnect")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "check-sla-breaches-every-15-minutes": {
        "task": "apps.escalation.tasks.check_and_escalate_overdue_complaints",
        "schedule": crontab(minute="*/15"),
    },
    "send-sla-warning-reminders-hourly": {
        "task": "apps.escalation.tasks.send_sla_approaching_warnings",
        "schedule": crontab(minute=0),
    },
    "cleanup-expired-sessions-daily": {
        "task": "apps.accounts.tasks.cleanup_expired_sessions",
        "schedule": crontab(hour=2, minute=0),
    },
}
