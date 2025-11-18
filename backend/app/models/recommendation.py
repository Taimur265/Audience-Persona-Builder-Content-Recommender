import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base


class ContentRecommendation(Base):
    __tablename__ = "content_recommendations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)
    persona_id = Column(UUID(as_uuid=True), ForeignKey("audience_personas.id", ondelete="SET NULL"), nullable=True)

    # Recommendation details
    recommendation_type = Column(String(50))
    title = Column(String(255))
    description = Column(Text)

    # Content specifics
    suggested_topics = Column(JSONB)
    suggested_format = Column(String(100))
    suggested_length_minutes = Column(Integer)
    suggested_posting_time = Column(JSONB)

    # Supporting data
    reasoning = Column(Text)
    expected_performance = Column(JSONB)
    competitor_examples = Column(JSONB)

    # Gap analysis
    content_gap_score = Column(Numeric(4, 3))
    demand_score = Column(Numeric(4, 3))
    competition_score = Column(Numeric(4, 3))

    # Status tracking
    status = Column(String(50), default='pending')
    priority_score = Column(Integer)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="recommendations")
    persona = relationship("AudiencePersona", back_populates="recommendations")
    calendar_items = relationship("ContentCalendar", back_populates="recommendation")


class ABTestSuggestion(Base):
    __tablename__ = "ab_test_suggestions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    channel_id = Column(UUID(as_uuid=True), ForeignKey("connected_channels.id", ondelete="CASCADE"), nullable=False)
    persona_id = Column(UUID(as_uuid=True), ForeignKey("audience_personas.id", ondelete="SET NULL"), nullable=True)

    # Test details
    test_type = Column(String(50))
    hypothesis = Column(Text)

    # Variants
    variant_a = Column(JSONB)
    variant_b = Column(JSONB)

    # Expected outcomes
    primary_metric = Column(String(50))
    expected_lift_percentage = Column(Numeric(5, 2))

    # Status
    status = Column(String(50), default='suggested')
    result_summary = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    channel = relationship("ConnectedChannel", back_populates="ab_tests")
    persona = relationship("AudiencePersona", back_populates="ab_tests")
