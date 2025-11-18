import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, BigInteger, Text, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base


class ConnectedChannel(Base):
    __tablename__ = "connected_channels"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(50), nullable=False)
    platform_channel_id = Column(String(255), nullable=False)
    channel_name = Column(String(255))
    channel_url = Column(String(500))
    access_token = Column(Text)
    refresh_token = Column(Text)
    token_expires_at = Column(DateTime)
    subscriber_count = Column(Integer)
    total_views = Column(BigInteger)
    last_synced_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('user_id', 'platform', 'platform_channel_id', name='uix_user_platform_channel'),
    )

    # Relationships
    user = relationship("User", back_populates="channels")
    analytics = relationship("ChannelAnalytics", back_populates="channel", cascade="all, delete-orphan")
    videos = relationship("Video", back_populates="channel", cascade="all, delete-orphan")
    personas = relationship("AudiencePersona", back_populates="channel", cascade="all, delete-orphan")
    recommendations = relationship("ContentRecommendation", back_populates="channel", cascade="all, delete-orphan")
    competitors = relationship("Competitor", back_populates="channel", cascade="all, delete-orphan")
    calendar_items = relationship("ContentCalendar", back_populates="channel", cascade="all, delete-orphan")
    ab_tests = relationship("ABTestSuggestion", back_populates="channel", cascade="all, delete-orphan")
