from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from uuid import UUID


class PersonaCreate(BaseModel):
    persona_name: str
    persona_description: Optional[str] = None
    age_range: Optional[str] = None
    primary_gender: Optional[str] = None
    primary_locations: Optional[List[str]] = None
    primary_devices: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    pain_points: Optional[List[str]] = None
    goals: Optional[List[str]] = None
    content_preferences: Optional[List[str]] = None
    preferred_video_length: Optional[str] = None
    preferred_posting_times: Optional[List[Dict[str, str]]] = None
    engagement_style: Optional[str] = None


class PersonaUpdate(BaseModel):
    persona_name: Optional[str] = None
    persona_description: Optional[str] = None
    age_range: Optional[str] = None
    primary_gender: Optional[str] = None
    primary_locations: Optional[List[str]] = None
    primary_devices: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    pain_points: Optional[List[str]] = None
    goals: Optional[List[str]] = None
    content_preferences: Optional[List[str]] = None
    preferred_video_length: Optional[str] = None
    preferred_posting_times: Optional[List[Dict[str, str]]] = None
    engagement_style: Optional[str] = None
    is_active: Optional[bool] = None


class PersonaResponse(BaseModel):
    id: UUID
    channel_id: UUID
    persona_name: Optional[str]
    persona_avatar_url: Optional[str]
    persona_description: Optional[str]
    age_range: Optional[str]
    primary_gender: Optional[str]
    primary_locations: Optional[List[str]]
    primary_devices: Optional[List[str]]
    interests: Optional[List[str]]
    pain_points: Optional[List[str]]
    goals: Optional[List[str]]
    content_preferences: Optional[List[str]]
    preferred_video_length: Optional[str]
    preferred_posting_times: Optional[List[Dict[str, str]]]
    engagement_style: Optional[str]
    discovery_channels: Optional[List[str]]
    watch_patterns: Optional[Dict[str, any]]
    cluster_id: Optional[int]
    cluster_size_percentage: Optional[float]
    confidence_score: Optional[float]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PersonaCompare(BaseModel):
    personas: List[PersonaResponse]
    similarities: Dict[str, float]
    differences: List[Dict[str, any]]
    overlap_percentage: float


class PersonaMerge(BaseModel):
    persona_ids: List[UUID]
    new_name: str
