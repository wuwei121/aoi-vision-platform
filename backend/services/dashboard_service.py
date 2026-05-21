from collections import Counter

from models.detection_record import DetectionRecord


class DashboardService:
    @staticmethod
    def get_summary():
        records = DetectionRecord.query.all()
        total = len(records)
        ok_count = sum(1 for record in records if record.result == "OK")
        ng_count = sum(1 for record in records if record.result == "NG")
        avg_processing_time = (
            round(sum(record.processing_time for record in records) / total, 3)
            if total
            else 0
        )
        return {
            "total": total,
            "ok_count": ok_count,
            "ng_count": ng_count,
            "pass_rate": round(ok_count / total * 100, 2) if total else 0,
            "avg_processing_time": avg_processing_time,
        }

    @staticmethod
    def get_charts():
        records = DetectionRecord.query.order_by(DetectionRecord.created_at.asc()).all()
        result_counts = Counter(record.result for record in records)
        trend = Counter(record.created_at.strftime("%Y-%m-%d") for record in records)
        defect_distribution = Counter(
            "0" if record.defect_count == 0 else "1-2" if record.defect_count <= 2 else "3+"
            for record in records
        )
        recent_records = (
            DetectionRecord.query.order_by(DetectionRecord.created_at.desc()).limit(8).all()
        )
        return {
            "ok_ng": [
                {"name": "OK", "value": result_counts.get("OK", 0)},
                {"name": "NG", "value": result_counts.get("NG", 0)},
            ],
            "defect_distribution": [
                {"name": "0 个缺陷", "value": defect_distribution.get("0", 0)},
                {"name": "1-2 个缺陷", "value": defect_distribution.get("1-2", 0)},
                {"name": "3 个以上缺陷", "value": defect_distribution.get("3+", 0)},
            ],
            "daily_trend": [
                {"date": date, "count": count}
                for date, count in sorted(trend.items(), key=lambda item: item[0])
            ],
            "recent_records": [record.to_dict() for record in recent_records],
        }
