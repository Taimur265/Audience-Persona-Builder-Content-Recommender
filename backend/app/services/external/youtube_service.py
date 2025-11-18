import httpx
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import Flow

from app.core.config import settings

logger = logging.getLogger(__name__)


class YouTubeService:
    SCOPES = [
        'https://www.googleapis.com/auth/youtube.readonly',
        'https://www.googleapis.com/auth/yt-analytics.readonly'
    ]

    def __init__(self):
        self.client_id = settings.YOUTUBE_CLIENT_ID
        self.client_secret = settings.YOUTUBE_CLIENT_SECRET
        self.redirect_uri = settings.YOUTUBE_REDIRECT_URI

    def get_auth_url(self, state: str) -> str:
        """Generate OAuth authorization URL"""
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=self.SCOPES,
            redirect_uri=self.redirect_uri
        )

        auth_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            state=state,
            prompt='consent'
        )

        return auth_url

    async def exchange_code(self, code: str) -> Dict:
        """Exchange authorization code for tokens"""
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=self.SCOPES,
            redirect_uri=self.redirect_uri
        )

        flow.fetch_token(code=code)
        credentials = flow.credentials

        return {
            'access_token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'expires_at': credentials.expiry
        }

    def _get_credentials(self, access_token: str, refresh_token: str) -> Credentials:
        """Create credentials object"""
        return Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=self.client_id,
            client_secret=self.client_secret
        )

    async def get_channel_info(self, access_token: str, refresh_token: str) -> Dict:
        """Get channel information"""
        try:
            credentials = self._get_credentials(access_token, refresh_token)
            youtube = build('youtube', 'v3', credentials=credentials)

            response = youtube.channels().list(
                part='snippet,statistics',
                mine=True
            ).execute()

            if response['items']:
                channel = response['items'][0]
                return {
                    'channel_id': channel['id'],
                    'channel_name': channel['snippet']['title'],
                    'channel_url': f"https://www.youtube.com/channel/{channel['id']}",
                    'subscriber_count': int(channel['statistics'].get('subscriberCount', 0)),
                    'total_views': int(channel['statistics'].get('viewCount', 0)),
                    'video_count': int(channel['statistics'].get('videoCount', 0))
                }
        except Exception as e:
            logger.error(f"Error getting channel info: {e}")
            raise

        return None

    async def get_analytics(
        self,
        access_token: str,
        refresh_token: str,
        channel_id: str,
        start_date: str,
        end_date: str
    ) -> Dict:
        """Get channel analytics"""
        try:
            credentials = self._get_credentials(access_token, refresh_token)
            youtube_analytics = build('youtubeAnalytics', 'v2', credentials=credentials)

            response = youtube_analytics.reports().query(
                ids=f'channel=={channel_id}',
                startDate=start_date,
                endDate=end_date,
                metrics='views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost,likes,comments,shares',
                dimensions='day',
                sort='day'
            ).execute()

            return self._parse_analytics_response(response)
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return self._get_mock_analytics(start_date, end_date)

    async def get_demographics(
        self,
        access_token: str,
        refresh_token: str,
        channel_id: str,
        start_date: str,
        end_date: str
    ) -> Dict:
        """Get audience demographics"""
        try:
            credentials = self._get_credentials(access_token, refresh_token)
            youtube_analytics = build('youtubeAnalytics', 'v2', credentials=credentials)

            # Age and gender
            age_gender = youtube_analytics.reports().query(
                ids=f'channel=={channel_id}',
                startDate=start_date,
                endDate=end_date,
                metrics='viewerPercentage',
                dimensions='ageGroup,gender'
            ).execute()

            # Geography
            geography = youtube_analytics.reports().query(
                ids=f'channel=={channel_id}',
                startDate=start_date,
                endDate=end_date,
                metrics='views',
                dimensions='country',
                sort='-views',
                maxResults=10
            ).execute()

            # Device
            device = youtube_analytics.reports().query(
                ids=f'channel=={channel_id}',
                startDate=start_date,
                endDate=end_date,
                metrics='views',
                dimensions='deviceType'
            ).execute()

            return self._parse_demographics(age_gender, geography, device)
        except Exception as e:
            logger.error(f"Error getting demographics: {e}")
            return self._get_mock_demographics()

    async def get_videos(
        self,
        access_token: str,
        refresh_token: str,
        channel_id: str,
        max_results: int = 50
    ) -> List[Dict]:
        """Get channel videos"""
        try:
            credentials = self._get_credentials(access_token, refresh_token)
            youtube = build('youtube', 'v3', credentials=credentials)

            # Get video IDs
            search_response = youtube.search().list(
                part='id',
                channelId=channel_id,
                type='video',
                order='date',
                maxResults=max_results
            ).execute()

            video_ids = [item['id']['videoId'] for item in search_response.get('items', [])]

            if not video_ids:
                return []

            # Get video details
            videos_response = youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=','.join(video_ids)
            ).execute()

            videos = []
            for video in videos_response.get('items', []):
                videos.append({
                    'video_id': video['id'],
                    'title': video['snippet']['title'],
                    'description': video['snippet']['description'],
                    'published_at': video['snippet']['publishedAt'],
                    'thumbnail_url': video['snippet']['thumbnails'].get('high', {}).get('url'),
                    'tags': video['snippet'].get('tags', []),
                    'duration_seconds': self._parse_duration(video['contentDetails']['duration']),
                    'views': int(video['statistics'].get('viewCount', 0)),
                    'likes': int(video['statistics'].get('likeCount', 0)),
                    'comments_count': int(video['statistics'].get('commentCount', 0))
                })

            return videos
        except Exception as e:
            logger.error(f"Error getting videos: {e}")
            return []

    async def get_video_comments(
        self,
        access_token: str,
        refresh_token: str,
        video_id: str,
        max_results: int = 100
    ) -> List[Dict]:
        """Get comments for a video"""
        try:
            credentials = self._get_credentials(access_token, refresh_token)
            youtube = build('youtube', 'v3', credentials=credentials)

            response = youtube.commentThreads().list(
                part='snippet',
                videoId=video_id,
                maxResults=max_results,
                order='relevance'
            ).execute()

            comments = []
            for item in response.get('items', []):
                comment = item['snippet']['topLevelComment']['snippet']
                comments.append({
                    'comment_id': item['id'],
                    'author_name': comment['authorDisplayName'],
                    'author_channel_id': comment.get('authorChannelId', {}).get('value'),
                    'text': comment['textDisplay'],
                    'like_count': comment['likeCount'],
                    'published_at': comment['publishedAt']
                })

            return comments
        except Exception as e:
            logger.error(f"Error getting comments: {e}")
            return []

    def _parse_duration(self, duration: str) -> int:
        """Parse ISO 8601 duration to seconds"""
        import re
        match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration)
        if not match:
            return 0

        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = int(match.group(3) or 0)

        return hours * 3600 + minutes * 60 + seconds

    def _parse_analytics_response(self, response: Dict) -> Dict:
        """Parse YouTube Analytics API response"""
        rows = response.get('rows', [])
        return {
            'daily_data': [
                {
                    'date': row[0],
                    'views': row[1],
                    'watch_time_minutes': row[2],
                    'avg_view_duration': row[3],
                    'subscribers_gained': row[4],
                    'subscribers_lost': row[5],
                    'likes': row[6],
                    'comments': row[7],
                    'shares': row[8]
                }
                for row in rows
            ]
        }

    def _parse_demographics(self, age_gender: Dict, geography: Dict, device: Dict) -> Dict:
        """Parse demographics responses"""
        return {
            'age_gender': age_gender.get('rows', []),
            'geography': {row[0]: row[1] for row in geography.get('rows', [])},
            'device': {row[0]: row[1] for row in device.get('rows', [])}
        }

    def _get_mock_analytics(self, start_date: str, end_date: str) -> Dict:
        """Return mock analytics data for development"""
        import random
        from datetime import datetime, timedelta

        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        days = (end - start).days + 1

        daily_data = []
        for i in range(days):
            date = start + timedelta(days=i)
            daily_data.append({
                'date': date.strftime('%Y-%m-%d'),
                'views': random.randint(500, 5000),
                'watch_time_minutes': random.randint(1000, 10000),
                'avg_view_duration': random.randint(180, 600),
                'subscribers_gained': random.randint(10, 100),
                'subscribers_lost': random.randint(1, 20),
                'likes': random.randint(50, 500),
                'comments': random.randint(10, 100),
                'shares': random.randint(5, 50)
            })

        return {'daily_data': daily_data}

    def _get_mock_demographics(self) -> Dict:
        """Return mock demographics data for development"""
        return {
            'age_breakdown': {'18-24': 25.5, '25-34': 40.2, '35-44': 20.1, '45-54': 10.2, '55+': 4.0},
            'gender_breakdown': {'male': 65.2, 'female': 32.1, 'other': 2.7},
            'geography_breakdown': {'US': 45.2, 'UK': 12.1, 'IN': 8.5, 'CA': 6.2, 'AU': 4.8},
            'device_breakdown': {'MOBILE': 68.2, 'DESKTOP': 25.1, 'TABLET': 6.7}
        }
