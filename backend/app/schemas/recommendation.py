from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from uuid import UUID


class RecommendationCreate(BaseModel):
    recommendation_type: str
    title: str
    description: Optional[str] = None
    suggested_topics: Optional[List[str]] = None
    suggested_format: Optional[str] = None
    suggested_length_minutes: Optional[int] = None
    suggested_posting_time: Optional[Dict[str, str]] = None
    reasoning: Optional[str] = None
    priority_score: Optional[int] = None


class RecommendationUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority_score: Optional[int] = None


class RecommendationResponse(BaseModel):
    id: UUID
    channel_id: UUID
    persona_id: Optional[UUID]
    recommendation_type: Optional[str]
    title: Optional[str]
    description: Optional[str]
    suggested_topics: Optional[List[str]]
    suggested_format: Optional[str]
    suggested_length_minutes: Optional[int]
    suggested_posting_time: Optional[Dict[str, str]]
    reasoning: Optional[str]
    expected_performance: Optional[Dict[str, any]]
    competitor_examples: Optional[List[Dict[str, any]]]
    content_gap_score: Optional[float]
    demand_score: Optional[float]
    competition_score: Optional[float]
    status: str
    priority_score: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class ContentGap(BaseModel):
    topic: str
    gap_type: str
    your_coverage: float
    competitor_coverage: Optional[float]
    opportunity_score: float
    suggested_angle: Optional[str]
    estimated_demand: Optional[int]


class TrendingTopic(BaseModel):
    topic: str
    trend_score: float
    search_volume: Optional[int]
    competition_level: str
    relevance_to_channel: float
