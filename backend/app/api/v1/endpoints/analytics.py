from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID
from datetime import date, timedelta
from typing import Optional

from app.db.base import get_db
from app.models.user import User
from app.models.channel import ConnectedChannel
from app.models.analytics import ChannelAnalytics
from app.models.video import Video, VideoComment
from app.schemas.analytics import AnalyticsOverview, DemographicsResponse, EngagementResponse
from app.schemas.video import VideoResponse, VideoDetailResponse, CommentAnalysis
from app.core.deps import get_current_user
from app.services.ml import CommentAnalyzer

router = APIRouter()


@router.get("/{channel_id}/overview", response_model=AnalyticsOverview)
async def get_analytics_overview(
    channel_id: UUID,
    start_date: date = Query(default=None),
    end_date: date = Query(default=None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get analytics overview for a channel"""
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

    # Default date range: last 30 days
    if not end_date:
        end_date = date.today()
    if not start_date:
        start_date = end_date - timedelta(days=30)

    # Get analytics data
    analytics_result = await db.execute(
        select(ChannelAnalytics).where(
            ChannelAnalytics.channel_id == channel_id,
            ChannelAnalytics.date >= start_date,
            ChannelAnalytics.date <= end_date
        ).order_by(ChannelAnalytics.date)
    )
    analytics = analytics_result.scalars().all()

    # Calculate totals
    total_views = sum(a.views or 0 for a in analytics)
    total_watch_time = sum(a.watch_time_minutes or 0 for a in analytics) / 60
    total_subs_gained = sum(a.subscribers_gained or 0 for a in analytics)
    total_subs_lost = sum(a.subscribers_lost or 0 for a in analytics)
    total_likes = sum(a.likes or 0 for a in analytics)
    total_comments = sum(a.comments or 0 for a in analytics)

    avg_duration = sum(a.avg_view_duration_seconds or 0 for a in analytics) / max(len(analytics), 1)
    engagement_rate = (total_likes + total_comments) / max(total_views, 1) * 100

    # Build trends
    views_trend = [{"date": a.date.isoformat(), "value": a.views or 0} for a in analytics]
    subs_trend = [{"date": a.date.isoformat(), "value": (a.subscribers_gained or 0) - (a.subscribers_lost or 0)} for a in analytics]

    # Calculate period comparison (vs previous period)
    prev_start = start_date - (end_date - start_date)
    prev_analytics_result = await db.execute(
        select(ChannelAnalytics).where(
            ChannelAnalytics.channel_id == channel_id,
            ChannelAnalytics.date >= prev_start,
            ChannelAnalytics.date < start_date
        )
    )
    prev_analytics = prev_analytics_result.scalars().all()

    prev_views = sum(a.views or 0 for a in prev_analytics)
    prev_watch_time = sum(a.watch_time_minutes or 0 for a in prev_analytics) / 60
    prev_engagement = sum((a.likes or 0) + (a.comments or 0) for a in prev_analytics)

    views_change = ((total_views - prev_views) / max(prev_views, 1)) * 100 if prev_views else 0
    watch_time_change = ((total_watch_time - prev_watch_time) / max(prev_watch_time, 1)) * 100 if prev_watch_time else 0
    engagement_change = ((total_likes + total_comments - prev_engagement) / max(prev_engagement, 1)) * 100 if prev_engagement else 0

    return AnalyticsOverview(
        total_views=total_views,
        total_watch_time_hours=round(total_watch_time, 1),
        total_subscribers=channel.subscriber_count or 0,
        subscriber_change=total_subs_gained - total_subs_lost,
        avg_view_duration_seconds=int(avg_duration),
        engagement_rate=round(engagement_rate, 2),
        top_traffic_source="Search",  # Would come from actual data
        views_trend=views_trend,
        subscribers_trend=subs_trend,
        views_change_percent=round(views_change, 1),
        watch_time_change_percent=round(watch_time_change, 1),
        engagement_change_percent=round(engagement_change, 1)
    )


@router.get("/{channel_id}/demographics", response_model=DemographicsResponse)
async def get_demographics(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get audience demographics"""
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

    # Get most recent analytics with demographics
    analytics_result = await db.execute(
        select(ChannelAnalytics).where(
            ChannelAnalytics.channel_id == channel_id,
            ChannelAnalytics.age_demographics.isnot(None)
        ).order_by(ChannelAnalytics.date.desc()).limit(1)
    )
    analytics = analytics_result.scalar_one_or_none()

    if analytics and analytics.age_demographics:
        age_breakdown = analytics.age_demographics
        gender_breakdown = analytics.gender_demographics or {}
        geography_breakdown = analytics.geography_demographics or {}
        device_breakdown = analytics.device_demographics or {}
    else:
        # Default/mock data
        age_breakdown = {"18-24": 25.5, "25-34": 40.2, "35-44": 20.1, "45-54": 10.2, "55+": 4.0}
        gender_breakdown = {"male": 65.2, "female": 32.1, "other": 2.7}
        geography_breakdown = {"US": 45.2, "UK": 12.1, "IN": 8.5, "CA": 6.2, "AU": 4.8}
        device_breakdown = {"mobile": 68.2, "desktop": 25.1, "tablet": 6.7}

    # Find primary values
    primary_age = max(age_breakdown, key=age_breakdown.get) if age_breakdown else "25-34"
    primary_gender = max(gender_breakdown, key=gender_breakdown.get) if gender_breakdown else "male"
    top_countries = sorted(geography_breakdown, key=geography_breakdown.get, reverse=True)[:3] if geography_breakdown else ["US"]
    primary_device = max(device_breakdown, key=device_breakdown.get) if device_breakdown else "mobile"

    return DemographicsResponse(
        age_breakdown=age_breakdown,
        gender_breakdown=gender_breakdown,
        geography_breakdown=geography_breakdown,
        device_breakdown=device_breakdown,
        primary_age_group=primary_age,
        primary_gender=primary_gender,
        top_countries=top_countries,
        primary_device=primary_device
    )


@router.get("/{channel_id}/videos", response_model=list[VideoResponse])
async def get_videos(
    channel_id: UUID,
    sort_by: str = Query(default="views"),
    order: str = Query(default="desc"),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get channel videos"""
    # Verify channel ownership
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    # Build query
    query = select(Video).where(Video.channel_id == channel_id)

    # Apply sorting
    sort_column = getattr(Video, sort_by, Video.views)
    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    query = query.offset(offset).limit(limit)

    videos_result = await db.execute(query)
    videos = videos_result.scalars().all()

    # Calculate engagement rate for each video
    response = []
    for video in videos:
        engagement = (video.likes + video.comments_count) / max(video.views, 1) * 100
        video_dict = {
            "id": video.id,
            "platform_video_id": video.platform_video_id,
            "title": video.title,
            "thumbnail_url": video.thumbnail_url,
            "published_at": video.published_at,
            "duration_seconds": video.duration_seconds,
            "views": video.views,
            "likes": video.likes,
            "comments_count": video.comments_count,
            "engagement_rate": round(engagement, 2),
            "avg_percentage_viewed": float(video.avg_percentage_viewed) if video.avg_percentage_viewed else None
        }
        response.append(VideoResponse(**video_dict))

    return response


@router.get("/{channel_id}/videos/{video_id}", response_model=VideoDetailResponse)
async def get_video_detail(
    channel_id: UUID,
    video_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get video details"""
    result = await db.execute(
        select(Video).where(
            Video.id == video_id,
            Video.channel_id == channel_id
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(status_code=404, detail="Video not found")

    engagement = (video.likes + video.comments_count) / max(video.views, 1) * 100

    return VideoDetailResponse(
        id=video.id,
        platform_video_id=video.platform_video_id,
        title=video.title,
        description=video.description,
        thumbnail_url=video.thumbnail_url,
        published_at=video.published_at,
        duration_seconds=video.duration_seconds,
        tags=video.tags or [],
        category=video.category,
        views=video.views,
        likes=video.likes,
        dislikes=video.dislikes,
        comments_count=video.comments_count,
        shares=video.shares,
        avg_view_duration_seconds=video.avg_view_duration_seconds,
        avg_percentage_viewed=float(video.avg_percentage_viewed) if video.avg_percentage_viewed else None,
        click_through_rate=float(video.click_through_rate) if video.click_through_rate else None,
        retention_curve=video.retention_curve,
        engagement_rate=round(engagement, 2)
    )


@router.get("/{channel_id}/comments/analysis", response_model=CommentAnalysis)
async def get_comments_analysis(
    channel_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get comment sentiment and topic analysis"""
    # Verify channel ownership
    result = await db.execute(
        select(ConnectedChannel).where(
            ConnectedChannel.id == channel_id,
            ConnectedChannel.user_id == current_user.id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Channel not found")

    # Get all comments for channel
    comments_result = await db.execute(
        select(VideoComment).join(Video).where(Video.channel_id == channel_id)
    )
    comments = comments_result.scalars().all()

    if not comments:
        return CommentAnalysis(
            total_comments=0,
            sentiment_breakdown={"positive": 0, "neutral": 0, "negative": 0},
            avg_sentiment_score=0,
            top_topics=[],
            emotion_distribution={},
            topic_clusters=[],
            common_requests=[],
            common_praise=[],
            common_complaints=[]
        )

    # Analyze if not already analyzed
    analyzer = CommentAnalyzer()
    unanalyzed = [c for c in comments if not c.sentiment_label]

    if unanalyzed:
        texts = [c.comment_text for c in unanalyzed if c.comment_text]
        if texts:
            results = analyzer.analyze_sentiment(texts)
            for i, comment in enumerate(unanalyzed):
                if comment.comment_text and i < len(results):
                    comment.sentiment_score = results[i]['sentiment_score']
                    comment.sentiment_label = results[i]['sentiment_label']
            await db.commit()

    # Calculate stats
    sentiment_breakdown = {"positive": 0, "neutral": 0, "negative": 0}
    scores = []

    for c in comments:
        if c.sentiment_label:
            sentiment_breakdown[c.sentiment_label] = sentiment_breakdown.get(c.sentiment_label, 0) + 1
        if c.sentiment_score:
            scores.append(float(c.sentiment_score))

    avg_score = sum(scores) / len(scores) if scores else 0

    # Cluster topics
    texts = [c.comment_text for c in comments if c.comment_text]
    clusters = analyzer.cluster_topics(texts) if texts else {"clusters": {}}

    # Extract insights
    analyzed = [{"text": c.comment_text, "sentiment_score": float(c.sentiment_score) if c.sentiment_score else 0} for c in comments if c.comment_text]
    insights = analyzer.extract_insights(analyzed)

    return CommentAnalysis(
        total_comments=len(comments),
        sentiment_breakdown=sentiment_breakdown,
        avg_sentiment_score=round(avg_score, 3),
        top_topics=[],
        emotion_distribution={},
        topic_clusters=[{"id": k, **v} for k, v in clusters.get("clusters", {}).items()],
        common_requests=insights.get("common_requests", []),
        common_praise=insights.get("common_praise", []),
        common_complaints=insights.get("common_complaints", [])
    )
