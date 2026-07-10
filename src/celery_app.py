from celery import Celery
from src.config import settings

REDIS_URL = f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/0"

celery_app = Celery(
    "youtube_ai_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["src.tasks.ai_workers"]
)

celery_app.conf.update(
    task_track_started=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)