import csv
from io import StringIO

from flask import abort

from models.database import db
from models.detection_record import DetectionRecord


class RecordService:
    @staticmethod
    def list_records(result=None):
        query = DetectionRecord.query
        if result in {"OK", "NG"}:
            query = query.filter(DetectionRecord.result == result)
        return query.order_by(DetectionRecord.created_at.desc()).all()

    @staticmethod
    def get_record(record_id):
        record = db.session.get(DetectionRecord, record_id)
        if not record:
            abort(404, description="Detection record not found")
        return record

    @classmethod
    def delete_record(cls, record_id):
        record = cls.get_record(record_id)
        db.session.delete(record)
        db.session.commit()

    @classmethod
    def export_csv(cls, result=None):
        output = StringIO()
        output.write("\ufeff")
        writer = csv.writer(output)
        writer.writerow(
            [
                "id",
                "recipe_name",
                "image_name",
                "result",
                "defect_count",
                "max_defect_area",
                "total_defect_area",
                "outer_diameter",
                "inner_diameter",
                "center_offset",
                "processing_time",
                "reason",
                "created_at",
            ]
        )
        for record in cls.list_records(result=result):
            writer.writerow(
                [
                    record.id,
                    record.recipe.name if record.recipe else "",
                    record.image_name,
                    record.result,
                    record.defect_count,
                    record.max_defect_area,
                    record.total_defect_area,
                    record.outer_diameter,
                    record.inner_diameter,
                    record.center_offset,
                    record.processing_time,
                    record.reason or "",
                    record.created_at.isoformat() if record.created_at else "",
                ]
            )
        return output.getvalue()
