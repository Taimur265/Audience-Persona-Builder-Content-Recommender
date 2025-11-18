from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
import io
import csv
import json
from datetime import datetime

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.persona import AudiencePersona
from app.models.recommendation import ContentRecommendation
from app.core.deps import get_current_user

router = APIRouter()


@router.get("/{channel_id}/personas/pdf")
async def export_personas_pdf(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Export personas as PDF"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    personas_result = await db.execute(
        select(AudiencePersona).where(
            AudiencePersona.channel_id == channel_id,
            AudiencePersona.is_active == True
        )
    )
    personas = personas_result.scalars().all()

    # Generate simple text report (PDF generation would require reportlab)
    content = f"Audience Personas Report\n"
    content += f"Channel: {channel.channel_name}\n"
    content += f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}\n"
    content += "=" * 50 + "\n\n"

    for persona in personas:
        content += f"Persona: {persona.persona_name}\n"
        content += f"Description: {persona.persona_description}\n"
        content += f"Age Range: {persona.age_range}\n"
        content += f"Primary Gender: {persona.primary_gender}\n"
        content += f"Interests: {', '.join(persona.interests or [])}\n"
        content += f"Pain Points: {', '.join(persona.pain_points or [])}\n"
        content += f"Goals: {', '.join(persona.goals or [])}\n"
        content += f"Audience Size: {persona.cluster_size_percentage}%\n"
        content += "-" * 30 + "\n\n"

    return StreamingResponse(
        io.BytesIO(content.encode()),
        media_type="text/plain",
        headers={"Content-Disposition": f"attachment; filename=personas_{channel_id}.txt"}
    )


@router.get("/{channel_id}/recommendations/csv")
async def export_recommendations_csv(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Export recommendations as CSV"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    recs_result = await db.execute(
        select(ContentRecommendation).where(ContentRecommendation.channel_id == channel_id)
    )
    recommendations = recs_result.scalars().all()

    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        'Title', 'Type', 'Format', 'Length (min)', 'Status',
        'Priority', 'Gap Score', 'Reasoning', 'Created'
    ])

    # Data
    for rec in recommendations:
        writer.writerow([
            rec.title,
            rec.recommendation_type,
            rec.suggested_format,
            rec.suggested_length_minutes,
            rec.status,
            rec.priority_score,
            float(rec.content_gap_score) if rec.content_gap_score else '',
            rec.reasoning,
            rec.created_at.strftime('%Y-%m-%d') if rec.created_at else ''
        ])

    output.seek(0)

    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=recommendations_{channel_id}.csv"}
    )


@router.get("/{channel_id}/report")
async def export_full_report(
    channel_id: UUID,
    format: str = "json",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Export full channel report"""
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    channel = result.scalar_one_or_none()
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")

    # Get all data
    personas_result = await db.execute(
        select(AudiencePersona).where(AudiencePersona.channel_id == channel_id)
    )
    personas = personas_result.scalars().all()

    recs_result = await db.execute(
        select(ContentRecommendation).where(ContentRecommendation.channel_id == channel_id)
    )
    recommendations = recs_result.scalars().all()

    report = {
        "channel": {
            "name": channel.channel_name,
            "platform": channel.platform,
            "subscribers": channel.subscriber_count,
            "total_views": channel.total_views
        },
        "generated_at": datetime.utcnow().isoformat(),
        "personas": [
            {
                "name": p.persona_name,
                "description": p.persona_description,
                "age_range": p.age_range,
                "interests": p.interests,
                "size_percentage": float(p.cluster_size_percentage) if p.cluster_size_percentage else 0
            }
            for p in personas
        ],
        "recommendations": [
            {
                "title": r.title,
                "type": r.recommendation_type,
                "format": r.suggested_format,
                "priority": r.priority_score,
                "status": r.status
            }
            for r in recommendations
        ]
    }

    content = json.dumps(report, indent=2)

    return StreamingResponse(
        io.BytesIO(content.encode()),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=report_{channel_id}.json"}
    )
