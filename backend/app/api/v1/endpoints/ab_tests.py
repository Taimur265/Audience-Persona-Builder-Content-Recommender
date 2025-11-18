from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.recommendation import ABTestSuggestion
from app.models.persona import AudiencePersona
from app.schemas.ab_test import ABTestResponse, ABTestUpdate
from app.core.deps import get_current_user
from app.services.ml import ContentRecommendationEngine

router = APIRouter()


@router.get("/{channel_id}", response_model=list[ABTestResponse])
async def list_ab_tests(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List A/B test suggestions"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    tests_result = await db.execute(
        select(ABTestSuggestion).where(ABTestSuggestion.channel_id == channel_id)
    )
    return tests_result.scalars().all()


@router.post("/{channel_id}/generate", response_model=list[ABTestResponse])
async def generate_ab_tests(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate A/B test suggestions"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    # Get a persona
    persona_result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.channel_id == channel_id,
            AudiencePersona.is_active == True
        ).limit(1)
    )
    persona = persona_result.scalar_one_or_none()

    if not persona:
        persona_data = {
            'persona_name': 'General Audience',
            'interests': ['learning', 'entertainment'],
            'engagement_style': 'Active viewer'
        }
    else:
        persona_data = {
            'persona_name': persona.persona_name,
            'interests': persona.interests,
            'engagement_style': persona.engagement_style
        }

    # Generate tests
    engine = ContentRecommendationEngine()
    video_data = {'title': 'Sample Video', 'format': 'tutorial'}
    tests_data = engine.generate_ab_test_suggestions(video_data, persona_data)

    # Save tests
    new_tests = []
    for data in tests_data:
        test = ABTestSuggestion(
            channel_id=channel_id,
            persona_id=persona.id if persona else None,
            test_type=data.get('test_type'),
            hypothesis=data.get('hypothesis'),
            variant_a=data.get('variant_a'),
            variant_b=data.get('variant_b'),
            primary_metric=data.get('primary_metric'),
            expected_lift_percentage=data.get('expected_lift')
        )
        db.add(test)
        new_tests.append(test)

    await db.commit()
    for t in new_tests:
        await db.refresh(t)

    return new_tests


@router.get("/{channel_id}/{test_id}", response_model=ABTestResponse)
async def get_ab_test(
    channel_id: UUID,
    test_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get A/B test details"""
    result = await db.execute(
        select(ABTestSuggestion).where(
            ABTestSuggestion.id == test_id,
            ABTestSuggestion.channel_id == channel_id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(status_code=404, detail="A/B test not found")

    return test


@router.put("/{channel_id}/{test_id}", response_model=ABTestResponse)
async def update_ab_test(
    channel_id: UUID,
    test_id: UUID,
    test_update: ABTestUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update A/B test status or results"""
    result = await db.execute(
        select(ABTestSuggestion).where(
            ABTestSuggestion.id == test_id,
            ABTestSuggestion.channel_id == channel_id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(status_code=404, detail="A/B test not found")

    update_data = test_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(test, field, value)

    await db.commit()
    await db.refresh(test)

    return test
