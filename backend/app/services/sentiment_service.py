import os
from typing import Dict, Set, Tuple, List
from app.config import SENTIMENT_DICT_DIR
from app.utils.text_processing import segment


class SentimentAnalyzer:
    def __init__(self):
        self.positive_words: Dict[str, float] = {}
        self.negative_words: Dict[str, float] = {}
        self.degree_words: Dict[str, float] = {}
        self.negation_words: Set[str] = set()
        self._loaded = False

    def load_dictionaries(self):
        if self._loaded:
            return
        self.positive_words = self._load_scored_dict("positive.txt")
        self.negative_words = self._load_scored_dict("negative.txt")
        self.degree_words = self._load_scored_dict("degree.txt")
        with open(os.path.join(SENTIMENT_DICT_DIR, "negation.txt"), "r", encoding="utf-8") as f:
            self.negation_words = {line.strip() for line in f if line.strip()}
        self._loaded = True

    def _load_scored_dict(self, filename: str) -> Dict[str, float]:
        result = {}
        path = os.path.join(SENTIMENT_DICT_DIR, filename)
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or "|" not in line:
                    continue
                parts = line.split("|")
                result[parts[0]] = float(parts[1])
        return result

    def analyze(self, text: str) -> Tuple[str, float]:
        self.load_dictionaries()
        score = self._compute_score(text)
        if score > 0.1:
            label = "positive"
        elif score < -0.1:
            label = "negative"
        else:
            label = "neutral"
        return label, round(score, 4)

    def _compute_score(self, text: str) -> float:
        words = segment(text)
        total_score = 0.0

        for i, word in enumerate(words):
            word_score = 0.0
            if word in self.positive_words:
                word_score = self.positive_words[word]
            elif word in self.negative_words:
                word_score = -self.negative_words[word]
            else:
                continue

            degree_multiplier = 1.0
            negation_count = 0
            start = max(0, i - 3)
            for j in range(start, i):
                w = words[j]
                if w in self.degree_words:
                    degree_multiplier = self.degree_words[w]
                if w in self.negation_words:
                    negation_count += 1

            if negation_count % 2 == 1:
                word_score = -word_score

            total_score += word_score * degree_multiplier

        normalized = total_score / (1 + abs(total_score))
        return normalized

    def analyze_batch(self, texts: List[str]) -> List[Tuple[str, float]]:
        self.load_dictionaries()
        return [self.analyze(t) for t in texts]


sentiment_analyzer = SentimentAnalyzer()
