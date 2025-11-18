import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Date, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base


class ChannelAnalytics(Base):
    __tablename__ = "channel_analytics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    views = Column(Integer)
    watch_time_minutes = Column(Integer)
    subscribers_gained = Column(Integer)
    subscribers_lost = Column(Integer)
    likes = Column(Integer)
    comments = Column(Integer)
    shares = Column(Integer)
    avg_view_duration_seconds = Column(Integer)

    # Demographics breakdown (JSONB for flexibility)
    age_demographics = Column(JSONB)
    gender_demographics = Column(JSONB)
    geography_demographics = Column(JSONB)
    device_demographics = Column(JSONB)
    traffic_sources = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('channel_id', 'date', name='uix_channel_date'),
    )

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="analytics")
