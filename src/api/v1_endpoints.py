import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from src.database.models import Video
from src.database.session import get_db
from src.schemas.video_schemas import YOUTUBE_REGEX, VideoCreateRequest
from src.tasks.ai_workers import download_transcript_task

router = APIRouter()

@router.post("/analyze")
async def analyze_video(payload: VideoCreateRequest, db: Session = Depends(get_db)):
    match = re.match(YOUTUBE_REGEX, payload.url)
    video_id = match.group(4) if match else "unknown"

    existing_video = db.query(Video).filter(Video.youtube_id == video_id).first()
    if existing_video:
        if existing_video.status == "FAILED":
                existing_video.status = "PENDING"
                existing_video.global_summary = None
                db.commit()

                download_transcript_task.delay(video_id, existing_video.id)  # pyright: ignore[reportFunctionMemberAccess]

                return {
                    "message": "One more time...",
                    "video_id": video_id,
                    "status": "PENDING"
                }

        return {
            "message": "This video is already analized",
            "video_id": video_id,
            "status": existing_video.status
        }

    new_video = Video(youtube_id=video_id, status="PENDING")
    db.add(new_video)
    db.commit()
    db.refresh(new_video)

    download_transcript_task.delay(video_id, new_video.id) # pyright: ignore[reportFunctionMemberAccess]

    return {
        "message": "The video has been successfully added to the processing queue",
        "video_id": video_id,
        "status": "PENDING"
    }

@router.get("/status/{video_id}")
async def get_video_status(video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.youtube_id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="No video with that ID was found in the system")

    return {
        "video_id": video.youtube_id,
        "status": video.status,
        "result_preview": video.global_summary,
        "analyzed_at": video.created_at
    }
