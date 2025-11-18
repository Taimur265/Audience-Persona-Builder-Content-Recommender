from anthropic import Anthropic
import json
from typing import List, Dict
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class ContentRecommendationEngine:
    def __init__(self):
        self.client = None
        if settings.ANTHROPIC_API_KEY:
            self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def generate_recommendations(
        self,
        channel_data: Dict,
        personas: List[Dict],
        content_gaps: List[Dict],
        competitor_data: List[Dict],
        count: int = 10
    ) -> List[Dict]:
        """Generate content recommendations"""

        prompt = f"""You are a content strategy expert. Based on the following data, generate {count} specific content recommendations.

CHANNEL OVERVIEW:
- Niche: {channel_data.get('niche', 'General')}
- Subscriber count: {channel_data.get('subscribers', 0):,}
- Average views: {channel_data.get('avg_views', 0):,}
- Top performing content types: {channel_data.get('top_formats', [])}

AUDIENCE PERSONAS:
{json.dumps(personas[:3], indent=2)}

CONTENT GAPS (opportunities):
{json.dumps(content_gaps[:10], indent=2)}

COMPETITOR INSIGHTS:
- Top competitor topics: {[c.get('primary_topics', []) for c in competitor_data[:3]]}
- Underserved areas: {channel_data.get('underserved_topics', [])}

Generate recommendations as a JSON array. Each recommendation should have:
{{
    "title": "Specific video title idea",
    "description": "What the video should cover",
    "target_personas": ["persona names this appeals to"],
    "format": "tutorial/review/vlog/comparison/etc",
    "suggested_length_minutes": 10,
    "key_points": ["point 1", "point 2", "point 3"],
    "hook_idea": "First 5 seconds hook concept",
    "cta_suggestion": "Call to action",
    "reasoning": "Why this will perform well",
    "expected_performance": {{
        "estimated_views": 10000,
        "engagement_rate": 8.5
    }},
    "priority_score": 85
}}

Focus on:
1. Filling content gaps with high opportunity scores
2. Matching persona preferences and pain points
3. Differentiating from competitors
4. Building on channel's proven strengths

Return ONLY the JSON array, no other text."""

        if self.client:
            try:
                response = self.client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=4000,
                    messages=[{"role": "user", "content": prompt}]
                )

                response_text = response.content[0].text
                # Try to extract JSON from response
                if '```json' in response_text:
                    response_text = response_text.split('```json')[1].split('```')[0]
                elif '```' in response_text:
                    response_text = response_text.split('```')[1].split('```')[0]

                recommendations = json.loads(response_text.strip())

                # Add metadata
                for i, rec in enumerate(recommendations):
                    rec['recommendation_type'] = 'ai_generated'
                    rec['gap_score'] = self._match_to_gap(rec, content_gaps)

                return recommendations

            except Exception as e:
                logger.error(f"Error generating recommendations with Claude: {e}")

        # Fallback recommendations
        return self._generate_default_recommendations(channel_data, personas, content_gaps, count)

    def generate_ab_test_suggestions(
        self,
        video_data: Dict,
        persona: Dict
    ) -> List[Dict]:
        """Generate A/B test suggestions for a video concept"""

        prompt = f"""Based on this video concept and target persona, suggest 3 A/B tests:

VIDEO: {video_data.get('title')}
FORMAT: {video_data.get('format')}
TARGET PERSONA: {persona.get('persona_name')}
- Interests: {persona.get('interests')}
- Engagement style: {persona.get('engagement_style')}

For each test, provide:
{{
    "test_type": "thumbnail/title/hook/cta/length",
    "hypothesis": "What you're testing and why",
    "variant_a": {{"description": "Control version"}},
    "variant_b": {{"description": "Test version"}},
    "primary_metric": "ctr/retention/engagement",
    "expected_lift": 15
}}

Return as JSON array only."""

        if self.client:
            try:
                response = self.client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=1500,
                    messages=[{"role": "user", "content": prompt}]
                )

                response_text = response.content[0].text
                if '```json' in response_text:
                    response_text = response_text.split('```json')[1].split('```')[0]
                elif '```' in response_text:
                    response_text = response_text.split('```')[1].split('```')[0]

                return json.loads(response_text.strip())

            except Exception as e:
                logger.error(f"Error generating A/B tests with Claude: {e}")

        # Fallback A/B tests
        return self._generate_default_ab_tests(video_data)

    def _match_to_gap(self, recommendation: Dict, gaps: List[Dict]) -> float:
        """Calculate how well recommendation addresses gaps"""
        title_lower = recommendation.get('title', '').lower()

        for gap in gaps:
            if any(word in title_lower for word in gap.get('topic', '').lower().split()):
                return gap.get('opportunity_score', 0.5)

        return 0.5  # Default if no direct match

    def _generate_default_recommendations(
        self,
        channel_data: Dict,
        personas: List[Dict],
        content_gaps: List[Dict],
        count: int
    ) -> List[Dict]:
        """Generate default recommendations without AI"""

        templates = [
            {
                "title": "Complete Beginner's Guide to [Topic]",
                "description": "A comprehensive introduction for newcomers",
                "target_personas": ["Knowledge Seeker", "Engaged Enthusiast"],
                "format": "tutorial",
                "suggested_length_minutes": 15,
                "key_points": ["Basics explained", "Step-by-step walkthrough", "Common mistakes to avoid"],
                "hook_idea": "Start with a surprising fact or statistic",
                "cta_suggestion": "Subscribe for more tutorials",
                "reasoning": "Beginner content has high search volume and replay value",
                "expected_performance": {"estimated_views": 8000, "engagement_rate": 6.5},
                "priority_score": 80
            },
            {
                "title": "Top 10 Tips for [Topic]",
                "description": "Actionable tips viewers can implement immediately",
                "target_personas": ["Casual Viewer", "Engaged Enthusiast"],
                "format": "listicle",
                "suggested_length_minutes": 10,
                "key_points": ["Quick wins", "Expert insights", "Real examples"],
                "hook_idea": "Tease the most surprising tip",
                "cta_suggestion": "Comment your favorite tip",
                "reasoning": "List content is easy to consume and highly shareable",
                "expected_performance": {"estimated_views": 12000, "engagement_rate": 7.0},
                "priority_score": 85
            },
            {
                "title": "[Product A] vs [Product B]: Honest Comparison",
                "description": "Detailed comparison to help viewers make decisions",
                "target_personas": ["Knowledge Seeker"],
                "format": "comparison",
                "suggested_length_minutes": 12,
                "key_points": ["Feature comparison", "Price analysis", "Who should buy what"],
                "hook_idea": "Reveal your surprising winner upfront",
                "cta_suggestion": "Which do you prefer? Comment below",
                "reasoning": "Comparison content ranks well in search and drives engagement",
                "expected_performance": {"estimated_views": 10000, "engagement_rate": 8.0},
                "priority_score": 82
            },
            {
                "title": "How I [Achievement] in [Timeframe]",
                "description": "Personal story with actionable takeaways",
                "target_personas": ["Engaged Enthusiast", "Knowledge Seeker"],
                "format": "story",
                "suggested_length_minutes": 14,
                "key_points": ["The journey", "Key lessons", "What I'd do differently"],
                "hook_idea": "Show the end result first",
                "cta_suggestion": "Share your story in the comments",
                "reasoning": "Personal stories build connection and trust",
                "expected_performance": {"estimated_views": 9000, "engagement_rate": 9.0},
                "priority_score": 78
            },
            {
                "title": "[Common Problem] - How to Fix It",
                "description": "Solve a pain point your audience frequently mentions",
                "target_personas": ["Knowledge Seeker", "Casual Viewer"],
                "format": "problem-solution",
                "suggested_length_minutes": 8,
                "key_points": ["Problem explanation", "Step-by-step solution", "Prevention tips"],
                "hook_idea": "Empathize with the frustration first",
                "cta_suggestion": "Did this fix your problem? Let me know!",
                "reasoning": "Problem-solving content has evergreen value",
                "expected_performance": {"estimated_views": 15000, "engagement_rate": 7.5},
                "priority_score": 88
            }
        ]

        recommendations = []
        for i in range(min(count, len(templates))):
            rec = templates[i].copy()
            rec['recommendation_type'] = 'template'
            rec['gap_score'] = 0.5
            recommendations.append(rec)

        return recommendations

    def _generate_default_ab_tests(self, video_data: Dict) -> List[Dict]:
        """Generate default A/B test suggestions"""
        return [
            {
                "test_type": "thumbnail",
                "hypothesis": "Thumbnails with faces get higher CTR",
                "variant_a": {"description": "Text-only thumbnail"},
                "variant_b": {"description": "Thumbnail with expressive face"},
                "primary_metric": "ctr",
                "expected_lift": 20
            },
            {
                "test_type": "title",
                "hypothesis": "Numbers in titles increase clicks",
                "variant_a": {"description": "Descriptive title without numbers"},
                "variant_b": {"description": "Title with specific number (e.g., '7 ways to...')"},
                "primary_metric": "ctr",
                "expected_lift": 15
            },
            {
                "test_type": "hook",
                "hypothesis": "Question hooks improve retention",
                "variant_a": {"description": "Statement opening"},
                "variant_b": {"description": "Question that creates curiosity"},
                "primary_metric": "retention",
                "expected_lift": 10
            }
        ]
