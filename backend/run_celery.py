
from app import app, celery
from celery_config import register_tasks

register_tasks(celery)

__all__ = ["celery"]
