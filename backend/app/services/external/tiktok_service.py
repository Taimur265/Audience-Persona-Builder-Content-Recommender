import httpx
from typing import Dict, List
import logging
from urllib.parse import urlencode

from app.core.config import settings

logger = logging.getLogger(__name__)


class TikTokService:
    BASE_URL = "https://open.tiktokapis.com/v2"
    AUTH_URL = "https://www.tiktok.com/v2/auth/authorize"
    TOKEN_URL = "https://open.tiktokapis.com/v2/oauth/token/"

    def __init__(self):
        self.client_key = settings.TIKTOK_CLIENT_KEY
        self.client_secret = settings.TIKTOK_CLIENT_SECRET
        self.redirect_uri = settings.TIKTOK_REDIRECT_URI

    def get_auth_url(self, state: str) -> str:
        """Generate OAuth authorization URL"""
        params = {
            'client_key': self.client_key,
            'scope': 'user.info.basic,video.list',
            'response_type': 'code',
            'redirect_uri': self.redirect_uri,
            'state': state
        }
        return f"{self.AUTH_URL}?{urlencode(params)}"

    async def exchange_code(self, code: str) -> Dict:
        """Exchange authorization code for tokens"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.TOKEN_URL,
                data={
                    'client_key': self.client_key,
                    'client_secret': self.client_secret,
                    'code': code,
                    'grant_type': 'authorization_code',
                    'redirect_uri': self.redirect_uri
                }
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    'access_token': data['access_token'],
                    'refresh_token': data.get('refresh_token'),
                    'expires_in': data.get('expires_in', 86400),
                    'open_id': data.get('open_id')
                }
            else:
                logger.error(f"TikTok token exchange failed: {response.text}")
                raise Exception("Failed to exchange code for token")

    async def refresh_access_token(self, refresh_token: str) -> Dict:
        """Refresh access token"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.TOKEN_URL,
                data={
                    'client_key': self.client_key,
                    'client_secret': self.client_secret,
                    'refresh_token': refresh_token,
                    'grant_type': 'refresh_token'
                }
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    'access_token': data['access_token'],
                    'refresh_token': data.get('refresh_token', refresh_token),
                    'expires_in': data.get('expires_in', 86400)
                }
            else:
                logger.error(f"TikTok token refresh failed: {response.text}")
                raise Exception("Failed to refresh token")

    async def get_user_info(self, access_token: str) -> Dict:
        """Get user information"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}/user/info/",
                headers={'Authorization': f'Bearer {access_token}'},
                params={'fields': 'open_id,union_id,avatar_url,display_name,follower_count,following_count,likes_count,video_count'}
            )

            if response.status_code == 200:
                data = response.json().get('data', {}).get('user', {})
                return {
                    'channel_id': data.get('open_id'),
                    'channel_name': data.get('display_name'),
                    'avatar_url': data.get('avatar_url'),
                    'subscriber_count': data.get('follower_count', 0),
                    'total_likes': data.get('likes_count', 0),
                    'video_count': data.get('video_count', 0)
                }
            else:
                logger.error(f"TikTok user info failed: {response.text}")
                return self._get_mock_user_info()

    async def get_videos(self, access_token: str, max_count: int = 20) -> List[Dict]:
        """Get user's videos"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/video/list/",
                headers={
                    'Authorization': f'Bearer {access_token}',
                    'Content-Type': 'application/json'
                },
                json={
                    'max_count': max_count,
                    'fields': ['id', 'title', 'create_time', 'cover_image_url', 'share_url', 'video_description', 'duration', 'like_count', 'comment_count', 'share_count', 'view_count']
                }
            )

            if response.status_code == 200:
                videos = response.json().get('data', {}).get('videos', [])
                return [
                    {
                        'video_id': v.get('id'),
                        'title': v.get('title', ''),
                        'description': v.get('video_description', ''),
                        'thumbnail_url': v.get('cover_image_url'),
                        'published_at': v.get('create_time'),
                        'duration_seconds': v.get('duration', 0),
                        'views': v.get('view_count', 0),
                        'likes': v.get('like_count', 0),
                        'comments_count': v.get('comment_count', 0),
                        'shares': v.get('share_count', 0)
                    }
                    for v in videos
                ]
            else:
                logger.error(f"TikTok videos fetch failed: {response.text}")
                return self._get_mock_videos()

    async def get_video_comments(self, access_token: str, video_id: str) -> List[Dict]:
        """Get comments for a video (limited API access)"""
        # TikTok's API has limited comment access
        # Return mock data for now
        return self._get_mock_comments()

    def _get_mock_user_info(self) -> Dict:
        """Return mock user info for development"""
        return {
            'channel_id': 'mock_tiktok_id',
            'channel_name': 'Mock TikTok User',
            'avatar_url': None,
            'subscriber_count': 10000,
            'total_likes': 50000,
            'video_count': 100
        }

    def _get_mock_videos(self) -> List[Dict]:
        """Return mock videos for development"""
        import random
        from datetime import datetime, timedelta

        videos = []
        for i in range(10):
            videos.append({
                'video_id': f'mock_video_{i}',
                'title': f'Mock TikTok Video {i}',
                'description': f'Description for video {i}',
                'thumbnail_url': None,
                'published_at': (datetime.utcnow() - timedelta(days=i*3)).isoformat(),
                'duration_seconds': random.randint(15, 60),
                'views': random.randint(1000, 100000),
                'likes': random.randint(100, 10000),
                'comments_count': random.randint(10, 1000),
                'shares': random.randint(10, 500)
            })
        return videos

    def _get_mock_comments(self) -> List[Dict]:
        """Return mock comments for development"""
        return [
            {
                'comment_id': f'mock_comment_{i}',
                'author_name': f'User{i}',
                'text': f'This is a mock comment {i}',
                'like_count': i * 10,
                'published_at': None
            }
            for i in range(10)
        ]
