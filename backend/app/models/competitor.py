import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, ForeignKey, Boolean, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base


class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)

    # Competitor info
    competitor_platform = Column(String(50))
    competitor_channel_id = Column(String(255))
    competitor_name = Column(String(255))
    competitor_url = Column(String(500))

    # Metrics
    subscriber_count = Column(Integer)
    avg_views_per_video = Column(Integer)
    posting_frequency_per_week = Column(Numeric(4, 2))
    engagement_rate = Column(Numeric(5, 2))

    # Content analysis
    primary_topics = Column(JSONB)
    content_formats = Column(JSONB)
    avg_video_length_minutes = Column(Integer)

    # Tracking
    is_active = Column(Boolean, default=True)
    last_analyzed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="competitors")
