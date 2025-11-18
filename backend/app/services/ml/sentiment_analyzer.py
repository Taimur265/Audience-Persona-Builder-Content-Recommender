from transformers import pipeline
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class CommentAnalyzer:
    def __init__(self):
        self.sentiment_pipeline = None
        self.emotion_pipeline = None
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self._initialized = False

    def _initialize_models(self):
        if not self._initialized:
            try:
                self.sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
                )
                self.emotion_pipeline = pipeline(
                    "text-classification",
                    model="j-hartmann/emotion-english-distilroberta-base"
                )
                self._initialized = True
            except Exception as e:
                logger.warning(f"Failed to load ML models: {e}. Using fallback analysis.")
                self._initialized = False

    def analyze_sentiment(self, comments: List[str]) -> List[Dict]:
        """Analyze sentiment of comments batch"""
        self._initialize_models()
        results = []

        if not self._initialized:
            # Fallback simple analysis
            for comment in comments:
                score = self._simple_sentiment(comment)
                results.append({
                    'text': comment,
                    'sentiment_score': score,
                    'sentiment_label': 'positive' if score > 0.1 else 'negative' if score < -0.1 else 'neutral',
                    'emotion': 'neutral',
                    'emotion_score': 0.5
                })
            return results

        # Process in batches of 32
        for i in range(0, len(comments), 32):
            batch = comments[i:i+32]

            try:
                sentiments = self.sentiment_pipeline(batch)
                emotions = self.emotion_pipeline(batch)

                for j, comment in enumerate(batch):
                    sentiment = sentiments[j]
                    emotion = emotions[j]

                    # Convert to -1 to 1 scale
                    score = sentiment['score']
                    if sentiment['label'] == 'negative':
                        score = -score
                    elif sentiment['label'] == 'neutral':
                        score = 0

                    results.append({
                        'text': comment,
                        'sentiment_score': score,
                        'sentiment_label': sentiment['label'],
                        'emotion': emotion['label'],
                        'emotion_score': emotion['score']
                    })
            except Exception as e:
                logger.error(f"Error in batch sentiment analysis: {e}")
                for comment in batch:
                    score = self._simple_sentiment(comment)
                    results.append({
                        'text': comment,
                        'sentiment_score': score,
                        'sentiment_label': 'positive' if score > 0.1 else 'negative' if score < -0.1 else 'neutral',
                        'emotion': 'neutral',
                        'emotion_score': 0.5
                    })

        return results

    def _simple_sentiment(self, text: str) -> float:
        """Simple rule-based sentiment as fallback"""
        positive_words = ['great', 'awesome', 'love', 'excellent', 'amazing', 'helpful', 'thanks', 'good', 'best', 'fantastic']
        negative_words = ['bad', 'terrible', 'hate', 'awful', 'worst', 'horrible', 'useless', 'boring', 'waste', 'disappointing']

        text_lower = text.lower()
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)

        if pos_count + neg_count == 0:
            return 0.0
        return (pos_count - neg_count) / (pos_count + neg_count)

    def cluster_topics(self, comments: List[str], n_clusters: int = 5) -> Dict:
        """Cluster comments by topic"""
        if len(comments) < n_clusters:
            n_clusters = max(2, len(comments) // 2)

        if len(comments) < 2:
            return {
                'clusters': {},
                'labels': []
            }

        try:
            # Vectorize comments
            tfidf_matrix = self.vectorizer.fit_transform(comments)

            # Cluster
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(tfidf_matrix)

            # Extract top terms per cluster
            feature_names = self.vectorizer.get_feature_names_out()
            cluster_topics = {}

            for i in range(n_clusters):
                center = kmeans.cluster_centers_[i]
                top_indices = center.argsort()[-5:][::-1]
                top_terms = [feature_names[idx] for idx in top_indices]

                cluster_comments = [comments[j] for j in range(len(comments)) if clusters[j] == i]

                cluster_topics[i] = {
                    'top_terms': top_terms,
                    'size': len(cluster_comments),
                    'sample_comments': cluster_comments[:3]
                }

            return {
                'clusters': cluster_topics,
                'labels': clusters.tolist()
            }
        except Exception as e:
            logger.error(f"Error in topic clustering: {e}")
            return {
                'clusters': {},
                'labels': []
            }

    def extract_insights(self, analyzed_comments: List[Dict]) -> Dict:
        """Extract actionable insights from analyzed comments"""
        requests = []
        praise = []
        complaints = []

        request_keywords = ['please', 'can you', 'could you', 'would you', 'want', 'need', 'wish', 'hope']
        praise_keywords = ['love', 'great', 'awesome', 'amazing', 'helpful', 'thanks', 'best']
        complaint_keywords = ['don\'t like', 'hate', 'bad', 'worst', 'terrible', 'boring', 'confusing']

        for item in analyzed_comments:
            text_lower = item['text'].lower()

            if any(kw in text_lower for kw in request_keywords):
                requests.append(item['text'][:100])
            if any(kw in text_lower for kw in praise_keywords) and item['sentiment_score'] > 0:
                praise.append(item['text'][:100])
            if any(kw in text_lower for kw in complaint_keywords) or item['sentiment_score'] < -0.3:
                complaints.append(item['text'][:100])

        return {
            'common_requests': requests[:10],
            'common_praise': praise[:10],
            'common_complaints': complaints[:10]
        }
