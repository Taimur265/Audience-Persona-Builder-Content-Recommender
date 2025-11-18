from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from typing import Optional

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.persona import AudiencePersona
from app.models.recommendation import ContentRecommendation
from app.models.video import Video
from app.models.competitor import Competitor
from app.schemas.recommendation import RecommendationCreate, RecommendationUpdate, RecommendationResponse, ContentGap
from app.core.deps import get_current_user
from app.services.ml import ContentRecommendationEngine, ContentGapAnalyzer

router = APIRouter()


@router.get("/{channel_id}", response_model=list[RecommendationResponse])
async def list_recommendations(
    channel_id: UUID,
    persona_id: Optional[UUID] = None,
    recommendation_type: Optional[str] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List recommendations for a channel"""
    # Verify channel ownership
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    query = select(ContentRecommendation).where(ContentRecommendation.channel_id == channel_id)

    if persona_id:
        query = query.where(ContentRecommendation.persona_id == persona_id)
    if recommendation_type:
        query = query.where(ContentRecommendation.recommendation_type == recommendation_type)
    if status:
        query = query.where(ContentRecommendation.status == status)

    query = query.order_by(ContentRecommendation.priority_score.desc())

    result = await db.execute(query)
    return result.scalars().all()


@router.post("/{channel_id}/generate", response_model=list[RecommendationResponse])
async def generate_recommendations(
    channel_id: UUID,
    count: int = Query(default=10, le=20),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate content recommendations"""
    # Verify channel ownership
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    # Get channel data
    channel_data = {
        'niche': 'General',
        'subscribers': channel.subscriber_count or 0,
        'avg_views': 5000,
        'top_formats': ['tutorial', 'review']
    }

    # Get personas
    personas_result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.channel_id == channel_id,
            AudiencePersona.is_active == True
        )
    )
    personas = [
        {
            'persona_name': p.persona_name,
            'interests': p.interests,
            'pain_points': p.pain_points,
            'goals': p.goals,
            'content_preferences': p.content_preferences,
            'engagement_style': p.engagement_style
        }
        for p in personas_result.scalars().all()
    ]

    # Get videos for gap analysis
    videos_result = await db.execute(
        select(Video).where(Video.channel_id == channel_id)
    )
    your_videos = [
        {'title': v.title, 'tags': v.tags or [], 'views': v.views}
        for v in videos_result.scalars().all()
    ]

    # Get competitor data
    competitors_result = await db.execute(
        select(Competitor).where(Competitor.channel_id == channel_id)
    )
    competitor_data = [
        {'primary_topics': c.primary_topics or []}
        for c in competitors_result.scalars().all()
    ]

    # Analyze content gaps
    gap_analyzer = ContentGapAnalyzer()
    content_gaps = gap_analyzer.find_gaps(your_videos, [], ['tutorial', 'guide', 'review', 'comparison', 'tips'])

    # Generate recommendations
    engine = ContentRecommendationEngine()
    recommendations_data = engine.generate_recommendations(
        channel_data,
        personas,
        content_gaps,
        competitor_data,
        count
    )

    # Save recommendations
    new_recommendations = []
    for data in recommendations_data:
        rec = ContentRecommendation(
            channel_id=channel_id,
            recommendation_type=data.get('recommendation_type', 'topic'),
            title=data.get('title'),
            description=data.get('description'),
            suggested_topics=data.get('key_points', []),
            suggested_format=data.get('format'),
            suggested_length_minutes=data.get('suggested_length_minutes'),
            reasoning=data.get('reasoning'),
            expected_performance=data.get('expected_performance'),
            content_gap_score=data.get('gap_score'),
            priority_score=data.get('priority_score', 50)
        )
        db.add(rec)
        new_recommendations.append(rec)

    await db.commit()
    for r in new_recommendations:
        await db.refresh(r)

    return new_recommendations


@router.get("/{channel_id}/{rec_id}", response_model=RecommendationResponse)
async def get_recommendation(
    channel_id: UUID,
    rec_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get recommendation details"""
    result = await db.execute(
        select(ContentRecommendation).where(
            ContentRecommendation.id == rec_id,
            ContentRecommendation.channel_id == channel_id
        )
    )
    rec = result.scalar_one_or_none()

    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")

    return rec


@router.put("/{channel_id}/{rec_id}", response_model=RecommendationResponse)
async def update_recommendation(
    channel_id: UUID,
    rec_id: UUID,
    rec_update: RecommendationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update recommendation status"""
    result = await db.execute(
        select(ContentRecommendation).where(
            ContentRecommendation.id == rec_id,
            ContentRecommendation.channel_id == channel_id
        )
    )
    rec = result.scalar_one_or_none()

    if not rec:
        raise HTTPException(status_code=404, detail="Recommendation not found")

    update_data = rec_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rec, field, value)

    await db.commit()
    await db.refresh(rec)

    return rec


@router.get("/{channel_id}/content-gaps", response_model=list[ContentGap])
async def get_content_gaps(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get content gap analysis"""
    # Verify channel ownership
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    # Get your videos
    videos_result = await db.execute(
        select(Video).where(Video.channel_id == channel_id)
    )
    your_videos = [
        {'title': v.title, 'tags': v.tags or [], 'views': v.views}
        for v in videos_result.scalars().all()
    ]

    # Analyze gaps
    analyzer = ContentGapAnalyzer()
    gaps = analyzer.find_gaps(
        your_videos,
        [],
        ['beginner guide', 'advanced tutorial', 'comparison', 'review', 'tips and tricks', 'case study']
    )

    return [
        ContentGap(
            topic=g['topic'],
            gap_type=g['type'],
            your_coverage=g['your_coverage'],
            competitor_coverage=g.get('competitor_coverage'),
            opportunity_score=g['opportunity_score'],
            suggested_angle=None,
            estimated_demand=None
        )
        for g in gaps
    ]
