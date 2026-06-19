"""Celery app for Haki Yetu."""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")

app = Celery("haki_yetu")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

# Scheduled tasks (per spec Section 3.2)
app.conf.beat_schedule = {
    "escalate-stale-cases": {
        "task": "apps.cases.tasks.escalate_stale_cases",
        "schedule": crontab(hour=8, minute=0),  # daily 8am
    },
    "generate-weekly-case-summary": {
        "task": "apps.cases.tasks.generate_weekly_case_summary",
        "schedule": crontab(day_of_week=1, hour=7, minute=0),  # Mondays 7am
    },
    "purge-anonymous-sessions": {
        "task": "apps.cases.tasks.purge_anonymous_sessions",
        "schedule": crontab(hour=2, minute=0),  # daily 2am
    },
}


@app.task(bind=True, ignore_result=True)
def debug_task(self):  # pragma: no cover
    print(f"Request: {self.request!r}")
