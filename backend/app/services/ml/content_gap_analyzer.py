from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class ContentGapAnalyzer:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            stop_words='english'
        )

    def find_gaps(
        self,
        your_videos: List[Dict],
        competitor_videos: List[Dict],
        trending_topics: List[str]
    ) -> List[Dict]:
        """Identify content gaps and opportunities"""

        if not your_videos:
            your_videos = [{'title': 'placeholder', 'tags': []}]

        # Extract topics from videos
        your_topics = self._extract_topics(your_videos)
        competitor_topics = self._extract_topics(competitor_videos) if competitor_videos else []

        if not trending_topics:
            trending_topics = ['tutorial', 'guide', 'tips', 'review', 'comparison']

        # Build topic vectors
        all_topics = your_topics + competitor_topics + trending_topics

        try:
            tfidf_matrix = self.vectorizer.fit_transform(all_topics)

            n_your = len(your_topics)
            n_comp = len(competitor_topics)

            your_vectors = tfidf_matrix[:n_your]
            comp_vectors = tfidf_matrix[n_your:n_your+n_comp] if n_comp > 0 else None
            trend_vectors = tfidf_matrix[n_your+n_comp:]

            gaps = []

            # Find trending topics you haven't covered
            for i, trend in enumerate(trending_topics):
                your_similarity = cosine_similarity(
                    trend_vectors[i:i+1], your_vectors
                ).max() if your_vectors.shape[0] > 0 else 0

                comp_similarity = 0
                if comp_vectors is not None and comp_vectors.shape[0] > 0:
                    comp_similarity = cosine_similarity(
                        trend_vectors[i:i+1], comp_vectors
                    ).max()

                if your_similarity < 0.3:  # You haven't covered this
                    gaps.append({
                        'topic': trend,
                        'type': 'trending_gap',
                        'your_coverage': float(your_similarity),
                        'competitor_coverage': float(comp_similarity),
                        'opportunity_score': self._calculate_opportunity(
                            your_similarity, comp_similarity, is_trending=True
                        )
                    })

            # Find topics competitors cover that you don't
            if competitor_videos and comp_vectors is not None:
                for i, comp_topic in enumerate(competitor_topics):
                    your_similarity = cosine_similarity(
                        comp_vectors[i:i+1], your_vectors
                    ).max() if your_vectors.shape[0] > 0 else 0

                    if your_similarity < 0.3:
                        # Get video performance
                        comp_video = competitor_videos[i]

                        gaps.append({
                            'topic': comp_topic,
                            'type': 'competitor_gap',
                            'your_coverage': float(your_similarity),
                            'competitor_views': comp_video.get('views', 0),
                            'opportunity_score': self._calculate_opportunity(
                                your_similarity,
                                performance=comp_video.get('views', 0)
                            )
                        })

            # Sort by opportunity score
            gaps.sort(key=lambda x: x['opportunity_score'], reverse=True)

            return gaps[:20]  # Top 20 opportunities

        except Exception as e:
            logger.error(f"Error in content gap analysis: {e}")
            return []

    def _extract_topics(self, videos: List[Dict]) -> List[str]:
        """Extract topic strings from videos"""
        topics = []
        for video in videos:
            tags = video.get('tags', [])
            if isinstance(tags, str):
                tags = [tags]
            topic = f"{video.get('title', '')} {' '.join(tags)}"
            topics.append(topic)
        return topics

    def _calculate_opportunity(
        self,
        your_coverage: float,
        competitor_coverage: float = 0,
        performance: int = 0,
        is_trending: bool = False
    ) -> float:
        """Calculate opportunity score 0-1"""
        score = 1 - your_coverage  # Base: how much you haven't covered

        if is_trending:
            score *= 1.5  # Boost trending topics

        if competitor_coverage > 0.5:
            score *= 0.8  # Slight reduction if competitors dominate

        if performance > 0:
            # Normalize performance (assuming 100k views is good)
            perf_score = min(performance / 100000, 1)
            score *= (1 + perf_score)

        return min(score, 1.0)

    def analyze_content_overlap(
        self,
        your_videos: List[Dict],
        competitor_videos: List[Dict]
    ) -> Dict:
        """Analyze content overlap with competitors"""

        your_topics = self._extract_topics(your_videos)
        comp_topics = self._extract_topics(competitor_videos)

        if not your_topics or not comp_topics:
            return {
                'overlap_percentage': 0,
                'unique_to_you': [],
                'unique_to_competitor': [],
                'shared_topics': []
            }

        try:
            all_topics = your_topics + comp_topics
            tfidf_matrix = self.vectorizer.fit_transform(all_topics)

            your_vectors = tfidf_matrix[:len(your_topics)]
            comp_vectors = tfidf_matrix[len(your_topics):]

            # Calculate overlap
            similarity_matrix = cosine_similarity(your_vectors, comp_vectors)

            # Find unique and shared topics
            your_max_sim = similarity_matrix.max(axis=1)
            comp_max_sim = similarity_matrix.max(axis=0)

            unique_to_you = [your_topics[i] for i in range(len(your_topics)) if your_max_sim[i] < 0.3]
            unique_to_comp = [comp_topics[i] for i in range(len(comp_topics)) if comp_max_sim[i] < 0.3]
            shared = [your_topics[i] for i in range(len(your_topics)) if your_max_sim[i] >= 0.5]

            overlap = len(shared) / len(your_topics) * 100 if your_topics else 0

            return {
                'overlap_percentage': round(overlap, 1),
                'unique_to_you': unique_to_you[:10],
                'unique_to_competitor': unique_to_comp[:10],
                'shared_topics': shared[:10]
            }

        except Exception as e:
            logger.error(f"Error in overlap analysis: {e}")
            return {
                'overlap_percentage': 0,
                'unique_to_you': [],
                'unique_to_competitor': [],
                'shared_topics': []
            }
