import json
from typing import List, Tuple, Optional
from sqlalchemy.orm import Session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np

from app.models import TextEntry, TopicCluster
from app.utils.text_processing import segment_for_tfidf, segment_clean


class TopicClusteringService:
    def __init__(self, db: Session):
        self.db = db
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix = None

    def run_clustering(self, n_clusters: int = 8, min_df: int = 2, max_df: float = 0.8) -> List[dict]:
        entries = self.db.query(TextEntry).all()
        if len(entries) < n_clusters:
            n_clusters = max(2, len(entries) // 2)

        corpus = [segment_for_tfidf(e.content) for e in entries]

        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            min_df=min_df,
            max_df=max_df,
            token_pattern=r"(?u)\b\w+\b"
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)

        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(self.tfidf_matrix)

        self.db.query(TopicCluster).delete()
        self.db.commit()

        feature_names = self.vectorizer.get_feature_names_out()
        clusters = []

        for cluster_id in range(n_clusters):
            indices = [i for i, l in enumerate(labels) if l == cluster_id]
            if not indices:
                continue

            centroid = kmeans.cluster_centers_[cluster_id]
            top_indices = centroid.argsort()[-10:][::-1]
            keywords = [feature_names[i] for i in top_indices]

            distances = np.linalg.norm(
                self.tfidf_matrix[indices].toarray() - centroid, axis=1
            )
            rep_indices = np.argsort(distances)[:3]
            representative_ids = [entries[indices[i]].id for i in rep_indices]

            label = "/".join(keywords[:3])

            tc = TopicCluster(
                id=cluster_id,
                label=label,
                keywords=json.dumps(keywords, ensure_ascii=False),
                representative_texts=json.dumps(representative_ids),
                text_count=len(indices),
            )
            self.db.add(tc)

            for i in indices:
                entries[i].cluster_id = cluster_id

            clusters.append({
                "id": cluster_id,
                "label": label,
                "keywords": keywords,
                "text_count": len(indices),
            })

        self.db.commit()
        return clusters

    def get_global_keywords(self, top_n: int = 100) -> List[Tuple[str, float]]:
        entries = self.db.query(TextEntry).all()
        if not entries:
            return []

        corpus = [segment_for_tfidf(e.content) for e in entries]
        vectorizer = TfidfVectorizer(max_features=top_n, token_pattern=r"(?u)\b\w+\b")
        tfidf_matrix = vectorizer.fit_transform(corpus)

        feature_names = vectorizer.get_feature_names_out()
        scores = tfidf_matrix.sum(axis=0).A1
        word_scores = list(zip(feature_names, scores))
        word_scores.sort(key=lambda x: x[1], reverse=True)
        return word_scores[:top_n]
