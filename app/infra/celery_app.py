from celery import Celery
from core.config import settings

celery_app = Celery(
    "worker",
    broker=settings.REDIS_DIR,
    backend=settings.REDIS_DIR
)

celery_app.autodiscover_tasks(["tasks"])