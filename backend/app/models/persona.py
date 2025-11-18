import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Boolean, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base


class AudiencePersona(Base):
    __tablename__ = "audience_personas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)

    # Persona Identity
    persona_name = Column(String(100))
    persona_avatar_url = Column(String(500))
    persona_description = Column(Text)

    # Demographics
    age_range = Column(String(20))
    primary_gender = Column(String(20))
    primary_locations = Column(JSONB)
    primary_devices = Column(JSONB)

    # Psychographics
    interests = Column(JSONB)
    pain_points = Column(JSONB)
    goals = Column(JSONB)
    content_preferences = Column(JSONB)
    preferred_video_length = Column(String(50))
    preferred_posting_times = Column(JSONB)

    # Behavioral patterns
    engagement_style = Column(String(100))
    discovery_channels = Column(JSONB)
    watch_patterns = Column(JSONB)

    # Cluster metadata
    cluster_id = Column(Integer)
    cluster_size_percentage = Column(Numeric(5, 2))
    confidence_score = Column(Numeric(4, 3))

    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="personas")
    recommendations = relationship("ContentRecommendation", back_populates="persona")
    ab_tests = relationship("ABTestSuggestion", back_populates="persona")
