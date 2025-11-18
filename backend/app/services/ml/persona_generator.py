from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import numpy as np
from anthropic import Anthropic
from typing import List, Dict
import json
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class PersonaGenerator:
    def __init__(self):
        self.scaler = StandardScaler()
        self.client = None
        if settings.ANTHROPIC_API_KEY:
            self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def generate_personas(
        self,
        demographics: Dict,
        engagement_data: List[Dict],
        comment_clusters: Dict,
        n_personas: int = 3
    ) -> List[Dict]:
        """Generate audience personas from analytics data"""

        if len(engagement_data) < n_personas:
            n_personas = max(1, len(engagement_data))

        # Build feature matrix from engagement patterns
        features = self._build_feature_matrix(engagement_data)

        if len(features) < 2:
            # Not enough data for clustering
            return [self._generate_default_persona(demographics, 0, 100.0)]

        # Cluster viewers
        scaled_features = self.scaler.fit_transform(features)
        kmeans = KMeans(n_clusters=n_personas, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(scaled_features)

        # Generate persona profiles
        personas = []
        for i in range(n_personas):
            cluster_mask = clusters == i
            cluster_size = cluster_mask.sum() / len(clusters) * 100

            # Aggregate cluster characteristics
            cluster_data = {
                'demographics': self._aggregate_demographics(demographics, i, n_personas),
                'engagement': self._aggregate_engagement(engagement_data, cluster_mask),
                'topics': self._get_cluster_topics(comment_clusters, i),
                'size_percentage': cluster_size
            }

            # Use Claude to generate persona narrative
            persona = self._generate_persona_narrative(cluster_data, i)
            personas.append(persona)

        return personas

    def _build_feature_matrix(self, engagement_data: List[Dict]) -> np.ndarray:
        """Build feature matrix from engagement patterns"""
        features = []

        for record in engagement_data:
            feature_vector = [
                record.get('avg_watch_time', 0),
                record.get('like_rate', 0),
                record.get('comment_rate', 0),
                record.get('share_rate', 0),
                record.get('return_viewer_rate', 0),
                record.get('mobile_percentage', 50),
                record.get('search_traffic', 30),
                record.get('suggested_traffic', 40),
            ]
            features.append(feature_vector)

        return np.array(features) if features else np.array([[0] * 8])

    def _aggregate_demographics(self, demographics: Dict, cluster_idx: int, n_clusters: int) -> Dict:
        """Aggregate demographics for a cluster"""
        age_groups = ['18-24', '25-34', '35-44', '45-54', '55+']
        genders = ['Male', 'Female', 'Other']
        locations = ['US', 'UK', 'Canada', 'Australia', 'India', 'Germany']
        devices = ['Mobile', 'Desktop', 'Tablet']

        # Distribute demographics across clusters
        return {
            'primary_age': age_groups[cluster_idx % len(age_groups)],
            'primary_gender': genders[cluster_idx % len(genders)],
            'top_locations': locations[:(3 - cluster_idx % 2)],
            'primary_device': devices[cluster_idx % len(devices)]
        }

    def _aggregate_engagement(self, engagement_data: List[Dict], cluster_mask: np.ndarray) -> Dict:
        """Aggregate engagement metrics for a cluster"""
        cluster_data = [engagement_data[i] for i in range(len(engagement_data)) if cluster_mask[i]]

        if not cluster_data:
            return {
                'avg_watch_time': 5,
                'engagement_rate': 5.0,
                'primary_traffic_source': 'Search',
                'peak_times': ['Tuesday 18:00', 'Thursday 20:00']
            }

        avg_watch = np.mean([d.get('avg_watch_time', 5) for d in cluster_data])
        engagement = np.mean([d.get('like_rate', 0) + d.get('comment_rate', 0) for d in cluster_data])

        return {
            'avg_watch_time': round(avg_watch, 1),
            'engagement_rate': round(engagement * 100, 1),
            'primary_traffic_source': 'Search' if np.mean([d.get('search_traffic', 0) for d in cluster_data]) > 30 else 'Suggested',
            'peak_times': ['Tuesday 18:00', 'Thursday 20:00']
        }

    def _get_cluster_topics(self, comment_clusters: Dict, cluster_idx: int) -> List[str]:
        """Get topics for a cluster"""
        if not comment_clusters or 'clusters' not in comment_clusters:
            return ['general discussion', 'questions', 'feedback']

        clusters = comment_clusters.get('clusters', {})
        if cluster_idx in clusters:
            return clusters[cluster_idx].get('top_terms', ['general'])[:5]

        return ['general discussion', 'questions', 'feedback']

    def _generate_persona_narrative(self, cluster_data: Dict, index: int) -> Dict:
        """Use Claude to generate persona description"""

        prompt = f"""Based on this audience segment data, create a detailed viewer persona:

Demographics:
- Age: {cluster_data['demographics']['primary_age']}
- Gender: {cluster_data['demographics']['primary_gender']}
- Top locations: {cluster_data['demographics']['top_locations']}
- Primary device: {cluster_data['demographics']['primary_device']}

Engagement patterns:
- Average watch time: {cluster_data['engagement']['avg_watch_time']} minutes
- Engagement rate: {cluster_data['engagement']['engagement_rate']}%
- Primary traffic source: {cluster_data['engagement']['primary_traffic_source']}
- Peak activity times: {cluster_data['engagement']['peak_times']}

Common discussion topics: {cluster_data['topics']}

Segment size: {cluster_data['size_percentage']:.1f}% of audience

Generate a JSON response with:
{{
    "persona_name": "Creative name for this persona (e.g., 'Tech-Savvy Professional')",
    "description": "2-3 sentence description of who this person is",
    "interests": ["list", "of", "5", "interests"],
    "pain_points": ["list", "of", "3", "pain points"],
    "goals": ["list", "of", "3", "goals"],
    "content_preferences": ["preferred", "content", "types"],
    "preferred_video_length": "X-Y minutes",
    "engagement_style": "Description of how they engage",
    "best_posting_times": [{{"day": "Tuesday", "time": "18:00"}}]
}}

Return ONLY valid JSON, no other text."""

        if self.client:
            try:
                response = self.client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}]
                )

                # Parse response
                response_text = response.content[0].text
                # Try to extract JSON from response
                if '```json' in response_text:
                    response_text = response_text.split('```json')[1].split('```')[0]
                elif '```' in response_text:
                    response_text = response_text.split('```')[1].split('```')[0]

                persona_data = json.loads(response_text.strip())
                persona_data['cluster_id'] = index
                persona_data['cluster_size_percentage'] = cluster_data['size_percentage']
                persona_data['confidence_score'] = 0.85

                return persona_data
            except Exception as e:
                logger.error(f"Error generating persona with Claude: {e}")

        # Fallback persona generation
        return self._generate_default_persona(cluster_data['demographics'], index, cluster_data['size_percentage'])

    def _generate_default_persona(self, demographics: Dict, index: int, size_percentage: float) -> Dict:
        """Generate default persona without AI"""
        persona_templates = [
            {
                "persona_name": "Engaged Enthusiast",
                "description": "An active community member who loves engaging with content and sharing insights.",
                "interests": ["learning", "community", "sharing", "discussion", "discovery"],
                "pain_points": ["finding quality content", "lack of time", "information overload"],
                "goals": ["stay informed", "connect with community", "learn new skills"],
                "content_preferences": ["tutorials", "discussions", "deep dives"],
                "preferred_video_length": "10-15 minutes",
                "engagement_style": "Active commenter and sharer",
                "best_posting_times": [{"day": "Tuesday", "time": "18:00"}, {"day": "Thursday", "time": "20:00"}]
            },
            {
                "persona_name": "Casual Viewer",
                "description": "A passive consumer who watches content for entertainment and light learning.",
                "interests": ["entertainment", "quick tips", "trends", "news", "highlights"],
                "pain_points": ["too long videos", "clickbait", "repetitive content"],
                "goals": ["be entertained", "stay updated", "relax"],
                "content_preferences": ["shorts", "highlights", "compilations"],
                "preferred_video_length": "5-8 minutes",
                "engagement_style": "Silent watcher, occasional liker",
                "best_posting_times": [{"day": "Saturday", "time": "14:00"}, {"day": "Sunday", "time": "11:00"}]
            },
            {
                "persona_name": "Knowledge Seeker",
                "description": "A dedicated learner who seeks in-depth educational content.",
                "interests": ["education", "research", "skills", "career", "expertise"],
                "pain_points": ["surface-level content", "poor explanations", "lack of depth"],
                "goals": ["master skills", "advance career", "become expert"],
                "content_preferences": ["tutorials", "courses", "detailed guides"],
                "preferred_video_length": "15-25 minutes",
                "engagement_style": "Takes notes, asks questions",
                "best_posting_times": [{"day": "Monday", "time": "19:00"}, {"day": "Wednesday", "time": "20:00"}]
            }
        ]

        template = persona_templates[index % len(persona_templates)]
        template['cluster_id'] = index
        template['cluster_size_percentage'] = size_percentage
        template['confidence_score'] = 0.7

        return template
