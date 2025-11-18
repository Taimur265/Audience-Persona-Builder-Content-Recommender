from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from uuid import UUID


class CompetitorCreate(BaseModel):
    competitor_platform: str
    competitor_channel_id: str
    competitor_name: Optional[str] = None
    competitor_url: Optional[str] = None


class CompetitorUpdate(BaseModel):
    competitor_name: Optional[str] = None
    is_active: Optional[bool] = None


class CompetitorResponse(BaseModel):
    id: UUID
    channel_id: UUID
    competitor_platform: Optional[str]
    competitor_channel_id: Optional[str]
    competitor_name: Optional[str]
    competitor_url: Optional[str]
    subscriber_count: Optional[int]
    avg_views_per_video: Optional[int]
    posting_frequency_per_week: Optional[float]
    engagement_rate: Optional[float]
    primary_topics: Optional[List[str]]
    content_formats: Optional[List[str]]
    avg_video_length_minutes: Optional[int]
    is_active: bool
    last_analyzed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class CompetitorComparison(BaseModel):
    your_channel: Dict[str, any]
    competitors: List[Dict[str, any]]
    metrics_comparison: Dict[str, List[any]]
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]


class ContentGapAnalysis(BaseModel):
    topics_they_cover: List[str]
    topics_you_cover: List[str]
    gaps: List[Dict[str, any]]
    opportunities: List[Dict[str, any]]
