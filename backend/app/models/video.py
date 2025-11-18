import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, UniqueConstraint, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)
    platform_video_id = Column(String(255), nullable=False)
    title = Column(String(500))
    description = Column(Text)
    published_at = Column(DateTime)
    duration_seconds = Column(Integer)
    thumbnail_url = Column(String(500))
    tags = Column(JSONB)
    category = Column(String(100))

    # Performance metrics
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    dislikes = Column(Integer, default=0)
    comments_count = Column(Integer, default=0)
    shares = Column(Integer, default=0)

    # Engagement metrics
    avg_view_duration_seconds = Column(Integer)
    avg_percentage_viewed = Column(Numeric(5, 2))
    click_through_rate = Column(Numeric(5, 2))

    # Audience retention data
    retention_curve = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('channel_id', 'platform_video_id', name='uix_channel_video'),
    )

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="videos")
    comments = relationship("VideoComment", back_populates="video", cascade="all, delete-orphan")


class VideoComment(Base):
    __tablename__ = "video_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    video_id = Column(UUID(as_uuid=True), ForeignKey("videos.id", ondelete="CASCADE"), nullable=False)
    platform_comment_id = Column(String(255))
    author_name = Column(String(255))
    author_channel_id = Column(String(255))
    comment_text = Column(Text)
    like_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    published_at = Column(DateTime)

    # Analysis results
    sentiment_score = Column(Numeric(4, 3))
    sentiment_label = Column(String(20))
    topics = Column(JSONB)
    emotion_tags = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    video = relationship("Video", back_populates="comments")
