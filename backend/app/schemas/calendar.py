from pydantic import BaseModel
from typing import Optional, List
from datetime import date, time, datetime
from uuid import UUID


class CalendarItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    content_type: Optional[str] = None
    target_personas: Optional[List[UUID]] = None
    scheduled_date: date
    scheduled_time: Optional[time] = None
    platform: Optional[str] = None
    recommendation_id: Optional[UUID] = None


class CalendarItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content_type: Optional[str] = None
    target_personas: Optional[List[UUID]] = None
    scheduled_date: Optional[date] = None
    scheduled_time: Optional[time] = None
    platform: Optional[str] = None
    status: Optional[str] = None


class CalendarItemResponse(BaseModel):
    id: UUID
    channel_id: UUID
    recommendation_id: Optional[UUID]
    title: Optional[str]
    description: Optional[str]
    content_type: Optional[str]
    target_personas: Optional[List[UUID]]
    scheduled_date: Optional[date]
    scheduled_time: Optional[time]
    platform: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OptimalSlot(BaseModel):
    day: str
    time: str
    score: float
    reasoning: str
