from datetime import datetime
from typing import List, Optional
from sqlalchemy import ForeignKey, String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.base import Base

class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    youtube_id: Mapped[str] = mapped_column(String(11), unique=True, index=True)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PENDING")
    global_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    timecodes: Mapped[List["Timecode"]] = relationship(
        "Timecode", back_populates="video", cascade="all, delete-orphan"
    )
    insights: Mapped[List["Insight"]] = relationship(
        "Insight", back_populates="video", cascade="all, delete-orphan"
    )


class Timecode(Base):
    __tablename__ = "timecodes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"))
    timestamp: Mapped[str] = mapped_column(String(10)) 
    description: Mapped[str] = mapped_column(String(500))

    video: Mapped["Video"] = relationship("Video", back_populates="timecodes")


class Insight(Base):
    __tablename__ = "insights"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"))
    category: Mapped[str] = mapped_column(String(50))  # Например: "Tech", "Book", "Quote"
    content: Mapped[str] = mapped_column(Text)

    video: Mapped["Video"] = relationship("Video", back_populates="insights")