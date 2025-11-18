import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Date, Time, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base


class ContentCalendar(Base):
    __tablename__ = "content_calendar"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)
    recommendation_id = Column(UUID(as_uuid=True), ForeignKey("content_recommendations.id", ondelete="SET NULL"), nullable=True)

    # Content details
    title = Column(String(255))
    description = Column(Text)
    content_type = Column(String(50))
    target_personas = Column(JSONB)

    # Scheduling
    scheduled_date = Column(Date)
    scheduled_time = Column(Time)
    platform = Column(String(50))

    # Status
    status = Column(String(50), default='planned')

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="calendar_items")
    recommendation = relationship("ContentRecommendation", back_populates="calendar_items")
