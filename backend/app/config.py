import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'data', 'yuqing.db')}"
SENTIMENT_DICT_DIR = os.path.join(BASE_DIR, "data", "sentiment_dict")

ALERT_NEGATIVE_THRESHOLD = 0.5
ALERT_INCREASE_THRESHOLD = 0.2
ALERT_WINDOW_HOURS = 1
