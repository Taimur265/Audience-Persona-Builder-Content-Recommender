from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import date


class AnalyticsOverview(BaseModel):
    total_views: int
    total_watch_time_hours: float
    total_subscribers: int
    subscriber_change: int
    avg_view_duration_seconds: int
    engagement_rate: float
    top_traffic_source: str

    # Trends
    views_trend: List[Dict[str, any]]
    subscribers_trend: List[Dict[str, any]]

    # Period comparison
    views_change_percent: float
    watch_time_change_percent: float
    engagement_change_percent: float


class DemographicsResponse(BaseModel):
    age_breakdown: Dict[str, float]
    gender_breakdown: Dict[str, float]
    geography_breakdown: Dict[str, float]
    device_breakdown: Dict[str, float]

    # Insights
    primary_age_group: str
    primary_gender: str
    top_countries: List[str]
    primary_device: str


class EngagementResponse(BaseModel):
    total_likes: int
    total_comments: int
    total_shares: int
    engagement_rate: float

    # Breakdown by time
    engagement_by_day: List[Dict[str, any]]
    engagement_by_hour: List[Dict[str, any]]

    # Top engaging content
    top_liked_videos: List[Dict[str, any]]
    top_commented_videos: List[Dict[str, any]]

    # Trends
    engagement_trend: List[Dict[str, any]]


class TrafficSourcesResponse(BaseModel):
    sources: Dict[str, float]
    top_source: str
    trend: List[Dict[str, any]]


class GrowthResponse(BaseModel):
    subscriber_growth: List[Dict[str, any]]
    view_growth: List[Dict[str, any]]
    projected_subscribers: int
    projected_views: int
    growth_rate: float
