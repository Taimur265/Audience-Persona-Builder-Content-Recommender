from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from datetime import date
from typing import Optional

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.calendar import ContentCalendar
from app.models.persona import AudiencePersona
from app.schemas.calendar import CalendarItemCreate, CalendarItemUpdate, CalendarItemResponse, OptimalSlot
from app.core.deps import get_current_user

router = APIRouter()


@router.get("/{channel_id}", response_model=list[CalendarItemResponse])
async def get_calendar(
    channel_id: UUID,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get content calendar"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    query = select(ContentCalendar).where(ContentCalendar.channel_id == channel_id)

    if start_date:
        query = query.where(ContentCalendar.scheduled_date >= start_date)
    if end_date:
        query = query.where(ContentCalendar.scheduled_date <= end_date)

    query = query.order_by(ContentCalendar.scheduled_date)

    result = await db.execute(query)
    return result.scalars().all()


@router.post("/{channel_id}", response_model=CalendarItemResponse)
async def create_calendar_item(
    channel_id: UUID,
    item_in: CalendarItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add content to calendar"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    item = ContentCalendar(
        channel_id=channel_id,
        recommendation_id=item_in.recommendation_id,
        title=item_in.title,
        description=item_in.description,
        content_type=item_in.content_type,
        target_personas=[str(p) for p in item_in.target_personas] if item_in.target_personas else None,
        scheduled_date=item_in.scheduled_date,
        scheduled_time=item_in.scheduled_time,
        platform=item_in.platform
    )

    db.add(item)
    await db.commit()
    await db.refresh(item)

    return item


@router.put("/{channel_id}/{item_id}", response_model=CalendarItemResponse)
async def update_calendar_item(
    channel_id: UUID,
    item_id: UUID,
    item_update: CalendarItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update calendar item"""
    result = await db.execute(
        select(ContentCalendar).where(
            ContentCalendar.id == item_id,
            ContentCalendar.channel_id == channel_id
        )
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Calendar item not found")

    update_data = item_update.model_dump(exclude_unset=True)
    if 'target_personas' in update_data and update_data['target_personas']:
        update_data['target_personas'] = [str(p) for p in update_data['target_personas']]

    for field, value in update_data.items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)

    return item


@router.delete("/{channel_id}/{item_id}")
async def delete_calendar_item(
    channel_id: UUID,
    item_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete calendar item"""
    result = await db.execute(
        select(ContentCalendar).where(
            ContentCalendar.id == item_id,
            ContentCalendar.channel_id == channel_id
        )
    )
    item = result.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=404, detail="Calendar item not found")

    await db.delete(item)
    await db.commit()

    return {"message": "Calendar item deleted"}


@router.get("/{channel_id}/optimal-slots", response_model=list[OptimalSlot])
async def get_optimal_slots(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get optimal posting time slots based on persona data"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    # Get personas and their preferred times
    personas_result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.channel_id == channel_id,
            AudiencePersona.is_active == True
        )
    )
    personas = personas_result.scalars().all()

    # Aggregate preferred times
    time_scores = {}
    for persona in personas:
        for slot in (persona.preferred_posting_times or []):
            key = f"{slot.get('day', 'Tuesday')} {slot.get('time', '18:00')}"
            size = float(persona.cluster_size_percentage or 33)
            time_scores[key] = time_scores.get(key, 0) + size

    # Sort and return top slots
    sorted_slots = sorted(time_scores.items(), key=lambda x: x[1], reverse=True)

    if not sorted_slots:
        # Default slots
        sorted_slots = [
            ("Tuesday 18:00", 80),
            ("Thursday 19:00", 75),
            ("Saturday 14:00", 70)
        ]

    return [
        OptimalSlot(
            day=slot[0].split()[0],
            time=slot[0].split()[1] if len(slot[0].split()) > 1 else "18:00",
            score=min(slot[1], 100),
            reasoning=f"Preferred by {slot[1]:.0f}% of audience"
        )
        for slot in sorted_slots[:5]
    ]
