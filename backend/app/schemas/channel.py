from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class ChannelCreate(BaseModel):
    platform: str
    platform_channel_id: str
    channel_name: Optional[str] = None
    channel_url: Optional[str] = None


class ChannelUpdate(BaseModel):
    channel_name: Optional[str] = None
    channel_url: Optional[str] = None


class ChannelResponse(BaseModel):
    id: UUID
    platform: str
    platform_channel_id: str
    channel_name: Optional[str]
    channel_url: Optional[str]
    subscriber_count: Optional[int]
    total_views: Optional[int]
    last_synced_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class ChannelStatus(BaseModel):
    channel_id: UUID
    status: str
    last_synced_at: Optional[datetime]
    next_sync_at: Optional[datetime]
    sync_progress: Optional[int]
    error_message: Optional[str] = None
