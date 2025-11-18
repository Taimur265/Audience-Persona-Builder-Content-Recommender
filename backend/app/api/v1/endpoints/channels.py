from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID, uuid4
from datetime import datetime, timedelta

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.schemas.channel import ChannelResponse, ChannelStatus
from app.core.deps import get_current_user
from app.core.config import settings
from app.services.external import YouTubeService, TikTokService

router = APIRouter()

# Store state tokens temporarily (in production, use Redis)
oauth_states = {}


@router.get("", response_model=list[ChannelResponse])
async def list_channels(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all connected channels"""
    result = await db.execute(
        select(ConnectedChannel).where(ConnectedChannel.user_id == current_user.id)
    )
    return result.scalars().all()


@router.get("/connect/youtube")
async def connect_youtube(current_user: User = Depends(get_current_user)):
    """Initiate YouTube OAuth flow"""
    youtube_service = YouTubeService()

    # Generate state token
    state = str(uuid4())
    oauth_states[state] = {
        'user_id': str(current_user.id),
        'platform': 'youtube',
        'created_at': datetime.utcnow()
    }

    auth_url = youtube_service.get_auth_url(state)
    return {"auth_url": auth_url}


@router.get("/connect/youtube/callback")
async def youtube_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Handle YouTube OAuth callback"""
    if state not in oauth_states:
        raise HTTPException(status_code=400, detail="Invalid state token")

    state_data = oauth_states.pop(state)
    user_id = UUID(state_data['user_id'])

    youtube_service = YouTubeService()

    # Exchange code for tokens
    tokens = await youtube_service.exchange_code(code)

    # Get channel info
    channel_info = await youtube_service.get_channel_info(
        tokens['access_token'],
        tokens['refresh_token']
    )

    # Check channel limit
    result = await db.execute(
        select(ConnectedChannel).where(ConnectedChannel.user_id == user_id)
    )
    existing_channels = result.scalars().all()

    # Get user subscription
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one()

    tier_limits = {
        'free': settings.FREE_TIER_CHANNELS,
        'pro': settings.PRO_TIER_CHANNELS,
        'agency': settings.AGENCY_TIER_CHANNELS
    }
    limit = tier_limits.get(user.subscription_tier, 1)

    if len(existing_channels) >= limit:
        return RedirectResponse(
            url=f"http://localhost:3000/channels?error=limit_reached"
        )

    # Create or update channel
    channel = ConnectedChannel(
        user_id=user_id,
        platform='youtube',
        platform_channel_id=channel_info['channel_id'],
        channel_name=channel_info['channel_name'],
        channel_url=channel_info['channel_url'],
        access_token=tokens['access_token'],
        refresh_token=tokens['refresh_token'],
        token_expires_at=tokens.get('expires_at'),
        subscriber_count=channel_info['subscriber_count'],
        total_views=channel_info['total_views']
    )

    db.add(channel)
    await db.commit()

    return RedirectResponse(url="http://localhost:3000/channels?success=true")


@router.get("/connect/tiktok")
async def connect_tiktok(current_user: User = Depends(get_current_user)):
    """Initiate TikTok OAuth flow"""
    tiktok_service = TikTokService()

    state = str(uuid4())
    oauth_states[state] = {
        'user_id': str(current_user.id),
        'platform': 'tiktok',
        'created_at': datetime.utcnow()
    }

    auth_url = tiktok_service.get_auth_url(state)
    return {"auth_url": auth_url}


@router.get("/connect/tiktok/callback")
async def tiktok_callback(
    code: str = Query(...),
    state: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """Handle TikTok OAuth callback"""
    if state not in oauth_states:
        raise HTTPException(status_code=400, detail="Invalid state token")

    state_data = oauth_states.pop(state)
    user_id = UUID(state_data['user_id'])

    tiktok_service = TikTokService()

    # Exchange code for tokens
    tokens = await tiktok_service.exchange_code(code)

    # Get user info
    user_info = await tiktok_service.get_user_info(tokens['access_token'])

    # Create channel
    channel = ConnectedChannel(
        user_id=user_id,
        platform='tiktok',
        platform_channel_id=user_info['channel_id'],
        channel_name=user_info['channel_name'],
        access_token=tokens['access_token'],
        refresh_token=tokens.get('refresh_token'),
        token_expires_at=datetime.utcnow() + timedelta(seconds=tokens.get('expires_in', 86400)),
        subscriber_count=user_info['subscriber_count']
    )

    db.add(channel)
    await db.commit()

    return RedirectResponse(url="http://localhost:3000/channels?success=true")


@router.delete("/{channel_id}")
async def disconnect_channel(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Disconnect a channel"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()

    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    await db.delete(channel)
    await db.commit()

    return {"message": "Channel disconnected"}


@router.post("/{channel_id}/sync")
async def trigger_sync(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Trigger manual sync for a channel"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()

    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    # Trigger Celery task (implement in celery_app.py)
    # sync_channel_data.delay(str(channel_id))

    return {"message": "Sync initiated", "channel_id": channel_id}


@router.get("/{channel_id}/status", response_model=ChannelStatus)
async def get_channel_status(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get sync status for a channel"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()

    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    return ChannelStatus(
        channel_id=channel.id,
        status="synced" if channel.last_synced_at else "pending",
        last_synced_at=channel.last_synced_at,
        next_sync_at=channel.last_synced_at + timedelta(hours=24) if channel.last_synced_at else None,
        sync_progress=100 if channel.last_synced_at else 0
    )
