from celery_app import celery_app
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from datetime import datetime, timedelta
import logging

from app.core.config import settings
from app.models.channel import ConnectedChannel
from app.models.analytics import ChannelAnalytics
from app.models.video import Video, VideoComment
from app.services.external import YouTubeService, TikTokService
from app.services.ml import CommentAnalyzer

logger = logging.getLogger(__name__)

# Create sync engine for Celery tasks
engine = create_engine(settings.DATABASE_URL)


@celery_app.task(bind=True, max_retries=3)
def sync_channel_data(self, channel_id: str):
    """Sync data for a single channel"""
    try:
        with Session(engine) as db:
            channel = db.query(ConnectedChannel).filter(
                ConnectedChannel.id == channel_id
            ).first()

            if not channel:
                logger.error(f"Channel {channel_id} not found")
                return

            if channel.platform == "youtube":
                sync_youtube_channel(db, channel)
            elif channel.platform == "tiktok":
                sync_tiktok_channel(db, channel)

            channel.last_synced_at = datetime.utcnow()
            db.commit()

            logger.info(f"Successfully synced channel {channel_id}")

    except Exception as e:
        logger.error(f"Error syncing channel {channel_id}: {e}")
        self.retry(exc=e, countdown=60 * (self.request.retries + 1))


def sync_youtube_channel(db: Session, channel: ConnectedChannel):
    """Sync YouTube channel data"""
    import asyncio

    youtube = YouTubeService()

    # Get date range
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=30)

    # Run async functions in sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        # Get analytics
        analytics_data = loop.run_until_complete(
            youtube.get_analytics(
                channel.access_token,
                channel.refresh_token,
                channel.platform_channel_id,
                start_date.isoformat(),
                end_date.isoformat()
            )
        )

        # Save daily analytics
        for day_data in analytics_data.get('daily_data', []):
            existing = db.query(ChannelAnalytics).filter(
                ChannelAnalytics.channel_id == channel.id,
                ChannelAnalytics.date == day_data['date']
            ).first()

            if existing:
                existing.views = day_data.get('views', 0)
                existing.watch_time_minutes = day_data.get('watch_time_minutes', 0)
                existing.avg_view_duration_seconds = day_data.get('avg_view_duration', 0)
                existing.subscribers_gained = day_data.get('subscribers_gained', 0)
                existing.subscribers_lost = day_data.get('subscribers_lost', 0)
                existing.likes = day_data.get('likes', 0)
                existing.comments = day_data.get('comments', 0)
                existing.shares = day_data.get('shares', 0)
            else:
                analytics = ChannelAnalytics(
                    channel_id=channel.id,
                    date=day_data['date'],
                    views=day_data.get('views', 0),
                    watch_time_minutes=day_data.get('watch_time_minutes', 0),
                    avg_view_duration_seconds=day_data.get('avg_view_duration', 0),
                    subscribers_gained=day_data.get('subscribers_gained', 0),
                    subscribers_lost=day_data.get('subscribers_lost', 0),
                    likes=day_data.get('likes', 0),
                    comments=day_data.get('comments', 0),
                    shares=day_data.get('shares', 0)
                )
                db.add(analytics)

        # Get demographics
        demographics = loop.run_until_complete(
            youtube.get_demographics(
                channel.access_token,
                channel.refresh_token,
                channel.platform_channel_id,
                start_date.isoformat(),
                end_date.isoformat()
            )
        )

        # Update latest analytics with demographics
        latest = db.query(ChannelAnalytics).filter(
            ChannelAnalytics.channel_id == channel.id
        ).order_by(ChannelAnalytics.date.desc()).first()

        if latest:
            latest.age_demographics = demographics.get('age_breakdown')
            latest.gender_demographics = demographics.get('gender_breakdown')
            latest.geography_demographics = demographics.get('geography_breakdown')
            latest.device_demographics = demographics.get('device_breakdown')

        # Get videos
        videos = loop.run_until_complete(
            youtube.get_videos(
                channel.access_token,
                channel.refresh_token,
                channel.platform_channel_id
            )
        )

        for video_data in videos:
            existing = db.query(Video).filter(
                Video.channel_id == channel.id,
                Video.platform_video_id == video_data['video_id']
            ).first()

            if existing:
                existing.views = video_data.get('views', 0)
                existing.likes = video_data.get('likes', 0)
                existing.comments_count = video_data.get('comments_count', 0)
            else:
                video = Video(
                    channel_id=channel.id,
                    platform_video_id=video_data['video_id'],
                    title=video_data.get('title'),
                    description=video_data.get('description'),
                    published_at=video_data.get('published_at'),
                    duration_seconds=video_data.get('duration_seconds'),
                    thumbnail_url=video_data.get('thumbnail_url'),
                    tags=video_data.get('tags', []),
                    views=video_data.get('views', 0),
                    likes=video_data.get('likes', 0),
                    comments_count=video_data.get('comments_count', 0)
                )
                db.add(video)

        db.commit()

    finally:
        loop.close()


def sync_tiktok_channel(db: Session, channel: ConnectedChannel):
    """Sync TikTok channel data"""
    import asyncio

    tiktok = TikTokService()

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        # Get videos
        videos = loop.run_until_complete(
            tiktok.get_videos(channel.access_token)
        )

        for video_data in videos:
            existing = db.query(Video).filter(
                Video.channel_id == channel.id,
                Video.platform_video_id == video_data['video_id']
            ).first()

            if existing:
                existing.views = video_data.get('views', 0)
                existing.likes = video_data.get('likes', 0)
                existing.comments_count = video_data.get('comments_count', 0)
                existing.shares = video_data.get('shares', 0)
            else:
                video = Video(
                    channel_id=channel.id,
                    platform_video_id=video_data['video_id'],
                    title=video_data.get('title'),
                    description=video_data.get('description'),
                    published_at=video_data.get('published_at'),
                    duration_seconds=video_data.get('duration_seconds'),
                    thumbnail_url=video_data.get('thumbnail_url'),
                    views=video_data.get('views', 0),
                    likes=video_data.get('likes', 0),
                    comments_count=video_data.get('comments_count', 0),
                    shares=video_data.get('shares', 0)
                )
                db.add(video)

        db.commit()

    finally:
        loop.close()


@celery_app.task
def sync_all_channels():
    """Sync all active channels"""
    with Session(engine) as db:
        channels = db.query(ConnectedChannel).all()

        for channel in channels:
            sync_channel_data.delay(str(channel.id))

        logger.info(f"Queued sync for {len(channels)} channels")


@celery_app.task
def analyze_comments(channel_id: str):
    """Analyze comments for sentiment and topics"""
    with Session(engine) as db:
        comments = db.query(VideoComment).join(Video).filter(
            Video.channel_id == channel_id,
            VideoComment.sentiment_label.is_(None)
        ).limit(500).all()

        if not comments:
            return

        analyzer = CommentAnalyzer()
        texts = [c.comment_text for c in comments if c.comment_text]

        results = analyzer.analyze_sentiment(texts)

        for i, comment in enumerate(comments):
            if comment.comment_text and i < len(results):
                comment.sentiment_score = results[i]['sentiment_score']
                comment.sentiment_label = results[i]['sentiment_label']
                comment.emotion_tags = [results[i]['emotion']]

        db.commit()
        logger.info(f"Analyzed {len(comments)} comments for channel {channel_id}")


@celery_app.task
def cleanup_old_data():
    """Clean up old analytics data (keep 90 days)"""
    with Session(engine) as db:
        cutoff_date = datetime.utcnow() - timedelta(days=90)

        # Delete old comments
        deleted = db.query(VideoComment).filter(
            VideoComment.published_at < cutoff_date
        ).delete()

        db.commit()
        logger.info(f"Cleaned up {deleted} old records")
