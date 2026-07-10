from celery import current_task
from youtube_transcript_api import YouTubeTranscriptApi

from src.celery_app import celery_app
from src.database.models import Video
from src.database.session import SessionLocal
from src.services.ai_service import generate_summary


@celery_app.task(bind=True, max_retries=3)
def download_transcript_task(self, vid_id: str, db_video_id: int):
    print(f"[Worker] Start of video processing {vid_id}...")

    db = SessionLocal()
    video = None

    try:
        video = db.query(Video).filter(Video.id == db_video_id).first()
        if video:
            video.status = "PROCESSING"
            db.commit()

        yt_api = YouTubeTranscriptApi()

        print(f"[Worker] Downloading subtitles for {vid_id}...")
        transcript_data = yt_api.fetch(vid_id, languages=['ru', 'en'])
        full_text = " ".join([item.text for item in transcript_data])
        ai_summary = generate_summary(full_text)

        if video:
            video.global_summary = ai_summary
            video.status = "COMPLETED"
            db.commit()

        print(f"[Worker] Video {vid_id} succesfully processed!")
        return {"status": "success", "text_length": len(full_text)}

    except Exception as exc:
        print(f"[Worker] Error {vid_id}: {exc}")
        if video:
            video.status = "FAILED"
            db.commit()
        raise self.retry(exc=exc, countdown=10)

    finally:
        db.close()
