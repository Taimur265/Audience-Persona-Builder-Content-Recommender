from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from uuid import UUID


class VideoResponse(BaseModel):
    id: UUID
    platform_video_id: str
    title: Optional[str]
    thumbnail_url: Optional[str]
    published_at: Optional[datetime]
    duration_seconds: Optional[int]
    views: int
    likes: int
    comments_count: int
    engagement_rate: Optional[float]
    avg_percentage_viewed: Optional[float]

    class Config:
        from_attributes = True


class VideoDetailResponse(BaseModel):
    id: UUID
    platform_video_id: str
    title: Optional[str]
    description: Optional[str]
    thumbnail_url: Optional[str]
    published_at: Optional[datetime]
    duration_seconds: Optional[int]
    tags: Optional[List[str]]
    category: Optional[str]

    # Metrics
    views: int
    likes: int
    dislikes: int
    comments_count: int
    shares: int

    # Engagement
    avg_view_duration_seconds: Optional[int]
    avg_percentage_viewed: Optional[float]
    click_through_rate: Optional[float]

    # Retention
    retention_curve: Optional[List[Dict[str, any]]]

    # Computed
    engagement_rate: float

    class Config:
        from_attributes = True


class CommentResponse(BaseModel):
    id: UUID
    author_name: Optional[str]
    comment_text: Optional[str]
    like_count: int
    reply_count: int
    published_at: Optional[datetime]
    sentiment_score: Optional[float]
    sentiment_label: Optional[str]
    emotion_tags: Optional[List[str]]

    class Config:
        from_attributes = True


class CommentAnalysis(BaseModel):
    total_comments: int
    sentiment_breakdown: Dict[str, int]
    avg_sentiment_score: float
    top_topics: List[Dict[str, any]]
    emotion_distribution: Dict[str, int]
    topic_clusters: List[Dict[str, any]]
    common_requests: List[str]
    common_praise: List[str]
    common_complaints: List[str]
