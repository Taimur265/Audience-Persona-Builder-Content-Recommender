from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from typing import List

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.persona import AudiencePersona
from app.models.analytics import ChannelAnalytics
from app.models.video import VideoComment, Video
from app.schemas.persona import PersonaCreate, PersonaUpdate, PersonaResponse, PersonaCompare
from app.core.deps import get_current_user
from app.services.ml import PersonaGenerator, CommentAnalyzer

router = APIRouter()


@router.get("/{channel_id}", response_model=list[PersonaResponse])
async def list_personas(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all personas for a channel"""
    # Verify channel ownership
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    personas_result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.channel_id == channel_id,
            AudiencePersona.is_active == True
        )
    )
    return personas_result.scalars().all()


@router.post("/{channel_id}/generate", response_model=list[PersonaResponse])
async def generate_personas(
    channel_id: UUID,
    n_personas: int = 3,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate personas from analytics data"""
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

    # Get analytics data
    analytics_result = await db.execute(
        select(ChannelAnalytics).where(ChannelAnalytics.channel_id == channel_id)
    )
    analytics = analytics_result.scalars().all()

    # Get demographics from latest analytics
    demographics = {}
    if analytics:
        latest = analytics[-1]
        demographics = {
            'age': latest.age_demographics or {},
            'gender': latest.gender_demographics or {},
            'geography': latest.geography_demographics or {},
            'device': latest.device_demographics or {}
        }

    # Build engagement data
    engagement_data = []
    for a in analytics:
        engagement_data.append({
            'avg_watch_time': (a.avg_view_duration_seconds or 300) / 60,
            'like_rate': (a.likes or 0) / max(a.views or 1, 1),
            'comment_rate': (a.comments or 0) / max(a.views or 1, 1),
            'share_rate': (a.shares or 0) / max(a.views or 1, 1),
            'return_viewer_rate': 0.3,
            'mobile_percentage': 70,
            'search_traffic': 30,
            'suggested_traffic': 45
        })

    # Get comment clusters
    comments_result = await db.execute(
        select(VideoComment).join(Video).where(Video.channel_id == channel_id).limit(500)
    )
    comments = comments_result.scalars().all()

    comment_analyzer = CommentAnalyzer()
    comment_texts = [c.comment_text for c in comments if c.comment_text]
    comment_clusters = comment_analyzer.cluster_topics(comment_texts) if comment_texts else {}

    # Generate personas
    generator = PersonaGenerator()
    personas_data = generator.generate_personas(
        demographics,
        engagement_data if engagement_data else [{'avg_watch_time': 5}],
        comment_clusters,
        n_personas
    )

    # Deactivate old personas
    await db.execute(
        select(AudiencePersona).where(AudiencePersona.channel_id == channel_id)
    )
    old_personas_result = await db.execute(
        select(AudiencePersona).where(AudiencePersona.channel_id == channel_id)
    )
    for old_persona in old_personas_result.scalars().all():
        old_persona.is_active = False

    # Save new personas
    new_personas = []
    for data in personas_data:
        persona = AudiencePersona(
            channel_id=channel_id,
            persona_name=data.get('persona_name'),
            persona_description=data.get('description'),
            age_range=demographics.get('age', {}).keys().__iter__().__next__() if demographics.get('age') else '25-34',
            primary_gender=data.get('primary_gender', 'Male'),
            primary_locations=data.get('top_locations', ['US']),
            primary_devices=data.get('primary_device', ['Mobile']),
            interests=data.get('interests', []),
            pain_points=data.get('pain_points', []),
            goals=data.get('goals', []),
            content_preferences=data.get('content_preferences', []),
            preferred_video_length=data.get('preferred_video_length'),
            preferred_posting_times=data.get('best_posting_times', []),
            engagement_style=data.get('engagement_style'),
            cluster_id=data.get('cluster_id'),
            cluster_size_percentage=data.get('cluster_size_percentage'),
            confidence_score=data.get('confidence_score', 0.8)
        )
        db.add(persona)
        new_personas.append(persona)

    await db.commit()
    for p in new_personas:
        await db.refresh(p)

    return new_personas


@router.get("/{channel_id}/{persona_id}", response_model=PersonaResponse)
async def get_persona(
    channel_id: UUID,
    persona_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get persona details"""
    result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.id == persona_id,
            AudiencePersona.channel_id == channel_id
        )
    )
    persona = result.scalar_one_or_none()

    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")

    return persona


@router.put("/{channel_id}/{persona_id}", response_model=PersonaResponse)
async def update_persona(
    channel_id: UUID,
    persona_id: UUID,
    persona_update: PersonaUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update persona"""
    result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.id == persona_id,
            AudiencePersona.channel_id == channel_id
        )
    )
    persona = result.scalar_one_or_none()

    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")

    # Update fields
    update_data = persona_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(persona, field, value)

    await db.commit()
    await db.refresh(persona)

    return persona


@router.delete("/{channel_id}/{persona_id}")
async def delete_persona(
    channel_id: UUID,
    persona_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete persona"""
    result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.id == persona_id,
            AudiencePersona.channel_id == channel_id
        )
    )
    persona = result.scalar_one_or_none()

    if not persona:
        raise HTTPException(status_code=404, detail="Persona not found")

    await db.delete(persona)
    await db.commit()

    return {"message": "Persona deleted"}


@router.get("/{channel_id}/compare", response_model=PersonaCompare)
async def compare_personas(
    channel_id: UUID,
    persona_ids: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Compare multiple personas"""
    ids = [UUID(id.strip()) for id in persona_ids.split(",")]

    result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.id.in_(ids),
            AudiencePersona.channel_id == channel_id
        )
    )
    personas = result.scalars().all()

    if len(personas) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 personas to compare")

    # Calculate similarities and differences
    similarities = {}
    differences = []

    # Simple comparison logic
    all_interests = set()
    for p in personas:
        all_interests.update(p.interests or [])

    common_interests = all_interests.copy()
    for p in personas:
        common_interests &= set(p.interests or [])

    overlap = len(common_interests) / len(all_interests) * 100 if all_interests else 0

    return PersonaCompare(
        personas=[PersonaResponse.model_validate(p) for p in personas],
        similarities={"interests": overlap},
        differences=[],
        overlap_percentage=round(overlap, 1)
    )
