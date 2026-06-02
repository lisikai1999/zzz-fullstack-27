import os
import jieba
from typing import List, Set
from app.config import SENTIMENT_DICT_DIR


_stopwords: Set[str] = set()


def _load_stopwords() -> Set[str]:
    global _stopwords
    if _stopwords:
        return _stopwords
    path = os.path.join(SENTIMENT_DICT_DIR, "stopwords.txt")
    with open(path, "r", encoding="utf-8") as f:
        _stopwords = {line.strip() for line in f if line.strip()}
    return _stopwords


def segment(text: str) -> List[str]:
    return list(jieba.cut(text))


def segment_clean(text: str) -> List[str]:
    stopwords = _load_stopwords()
    words = jieba.cut(text)
    return [w.strip() for w in words if w.strip() and w.strip() not in stopwords and len(w.strip()) > 1]


def segment_for_tfidf(text: str) -> str:
    return " ".join(segment_clean(text))
