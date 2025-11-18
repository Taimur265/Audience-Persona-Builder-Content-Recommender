from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.competitor import Competitor
from app.models.video import Video
from app.schemas.competitor import CompetitorCreate, CompetitorUpdate, CompetitorResponse, CompetitorComparison
from app.core.deps import get_current_user
from app.services.ml import ContentGapAnalyzer

router = APIRouter()


@router.get("/{channel_id}", response_model=list[CompetitorResponse])
async def list_competitors(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List competitors for a channel"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    competitors_result = await db.execute(
        select(Competitor).where(
            Competitor.channel_id == channel_id,
            Competitor.is_active == True
        )
    )
    return competitors_result.scalars().all()


@router.post("/{channel_id}", response_model=CompetitorResponse)
async def add_competitor(
    channel_id: UUID,
    competitor_in: CompetitorCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a competitor to track"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    competitor = Competitor(
        channel_id=channel_id,
        competitor_platform=competitor_in.competitor_platform,
        competitor_channel_id=competitor_in.competitor_channel_id,
        competitor_name=competitor_in.competitor_name,
        competitor_url=competitor_in.competitor_url
    )

    db.add(competitor)
    await db.commit()
    await db.refresh(competitor)

    return competitor


@router.delete("/{channel_id}/{competitor_id}")
async def delete_competitor(
    channel_id: UUID,
    competitor_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a competitor"""
    result = await db.execute(
        select(Competitor).where(
            Competitor.id == competitor_id,
            Competitor.channel_id == channel_id
        )
    )
    competitor = result.scalar_one_or_none()

    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    await db.delete(competitor)
    await db.commit()

    return {"message": "Competitor deleted"}


@router.get("/{channel_id}/comparison", response_model=CompetitorComparison)
async def get_competitor_comparison(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get side-by-side comparison with competitors"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    competitors_result = await db.execute(
        select(Competitor).where(
            Competitor.channel_id == channel_id,
            Competitor.is_active == True
        )
    )
    competitors = competitors_result.scalars().all()

    your_channel = {
        'name': channel.channel_name,
        'subscribers': channel.subscriber_count,
        'platform': channel.platform
    }

    competitors_data = [
        {
            'name': c.competitor_name,
            'subscribers': c.subscriber_count,
            'avg_views': c.avg_views_per_video,
            'engagement_rate': float(c.engagement_rate) if c.engagement_rate else 0
        }
        for c in competitors
    ]

    return CompetitorComparison(
        your_channel=your_channel,
        competitors=competitors_data,
        metrics_comparison={
            'subscribers': [channel.subscriber_count or 0] + [c.subscriber_count or 0 for c in competitors],
            'engagement': [5.0] + [float(c.engagement_rate) if c.engagement_rate else 0 for c in competitors]
        },
        strengths=['Consistent posting', 'High engagement'],
        weaknesses=['Lower subscriber count'],
        opportunities=['Untapped topics', 'Collaboration potential']
    )
