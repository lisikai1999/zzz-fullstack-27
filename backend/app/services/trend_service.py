import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models import TextEntry, Alert
from app.config import ALERT_NEGATIVE_THRESHOLD, ALERT_INCREASE_THRESHOLD, ALERT_WINDOW_HOURS


class TrendService:
    def __init__(self, db: Session):
        self.db = db

    def get_mention_counts(self, window: str = "day", start: Optional[datetime.datetime] = None, end: Optional[datetime.datetime] = None) -> List[dict]:
        query = self.db.query(TextEntry)
        if start:
            query = query.filter(TextEntry.publish_time >= start)
        if end:
            query = query.filter(TextEntry.publish_time <= end)

        entries = query.order_by(TextEntry.publish_time).all()
        if not entries:
            return []

        buckets = {}
        for entry in entries:
            if window == "hour":
                key = entry.publish_time.strftime("%Y-%m-%d %H:00")
            elif window == "day":
                key = entry.publish_time.strftime("%Y-%m-%d")
            else:
                iso = entry.publish_time.isocalendar()
                key = f"{iso[0]}-W{iso[1]:02d}"
            buckets.setdefault(key, 0)
            buckets[key] += 1

        return [{"time": k, "count": v} for k, v in buckets.items()]

    def get_sentiment_trend(self, window: str = "day", start: Optional[datetime.datetime] = None, end: Optional[datetime.datetime] = None) -> List[dict]:
        query = self.db.query(TextEntry).filter(TextEntry.sentiment_label.isnot(None))
        if start:
            query = query.filter(TextEntry.publish_time >= start)
        if end:
            query = query.filter(TextEntry.publish_time <= end)

        entries = query.order_by(TextEntry.publish_time).all()
        if not entries:
            return []

        buckets = {}
        for entry in entries:
            if window == "hour":
                key = entry.publish_time.strftime("%Y-%m-%d %H:00")
            elif window == "day":
                key = entry.publish_time.strftime("%Y-%m-%d")
            else:
                iso = entry.publish_time.isocalendar()
                key = f"{iso[0]}-W{iso[1]:02d}"

            if key not in buckets:
                buckets[key] = {"pos_scores": [], "neg_scores": [], "count": 0}

            buckets[key]["count"] += 1
            if entry.sentiment_label == "positive":
                buckets[key]["pos_scores"].append(entry.sentiment_score or 0)
            elif entry.sentiment_label == "negative":
                buckets[key]["neg_scores"].append(entry.sentiment_score or 0)

        result = []
        for time_key, data in buckets.items():
            pos_avg = sum(data["pos_scores"]) / len(data["pos_scores"]) if data["pos_scores"] else 0
            neg_avg = sum(data["neg_scores"]) / len(data["neg_scores"]) if data["neg_scores"] else 0
            result.append({
                "time": time_key,
                "positive_avg": round(pos_avg, 4),
                "negative_avg": round(neg_avg, 4),
                "count": data["count"],
            })
        return result

    def check_alerts(self) -> List[Alert]:
        now = datetime.datetime.utcnow()
        current_start = now - datetime.timedelta(hours=ALERT_WINDOW_HOURS)
        prev_start = current_start - datetime.timedelta(hours=ALERT_WINDOW_HOURS)

        current_entries = self.db.query(TextEntry).filter(
            TextEntry.publish_time >= current_start,
            TextEntry.publish_time <= now,
            TextEntry.sentiment_label.isnot(None),
        ).all()

        prev_entries = self.db.query(TextEntry).filter(
            TextEntry.publish_time >= prev_start,
            TextEntry.publish_time < current_start,
            TextEntry.sentiment_label.isnot(None),
        ).all()

        new_alerts = []

        if current_entries:
            current_neg = sum(1 for e in current_entries if e.sentiment_label == "negative")
            current_ratio = current_neg / len(current_entries)

            prev_ratio = 0
            if prev_entries:
                prev_neg = sum(1 for e in prev_entries if e.sentiment_label == "negative")
                prev_ratio = prev_neg / len(prev_entries)

            if current_ratio >= ALERT_NEGATIVE_THRESHOLD:
                severity = "high" if current_ratio > 0.7 else "medium"
                alert = Alert(
                    alert_type="negative_spike",
                    description=f"当前时段负面比例达{current_ratio:.0%}，高于阈值{ALERT_NEGATIVE_THRESHOLD:.0%}",
                    severity=severity,
                    triggered_at=now,
                )
                self.db.add(alert)
                new_alerts.append(alert)

            increase = current_ratio - prev_ratio
            if increase >= ALERT_INCREASE_THRESHOLD:
                alert = Alert(
                    alert_type="negative_surge",
                    description=f"负面情感较上一时段增长{increase:.0%}（从{prev_ratio:.0%}升至{current_ratio:.0%}）",
                    severity="high" if increase > 0.3 else "medium",
                    triggered_at=now,
                )
                self.db.add(alert)
                new_alerts.append(alert)

        self.db.commit()
        return new_alerts
