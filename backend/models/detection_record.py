from datetime import datetime

from .database import db


class DetectionRecord(db.Model):
    __tablename__ = "detection_records"

    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(
        db.Integer, db.ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True
    )
    image_name = db.Column(db.String(255), nullable=False)
    original_image_path = db.Column(db.String(500), nullable=True)
    result_image_path = db.Column(db.String(500), nullable=True)
    result = db.Column(db.String(10), nullable=False, index=True)
    defect_count = db.Column(db.Integer, nullable=False, default=0)
    max_defect_area = db.Column(db.Float, nullable=False, default=0)
    total_defect_area = db.Column(db.Float, nullable=False, default=0)
    outer_diameter = db.Column(db.Float, nullable=True)
    inner_diameter = db.Column(db.Float, nullable=True)
    center_offset = db.Column(db.Float, nullable=True)
    processing_time = db.Column(db.Float, nullable=False, default=0)
    reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)

    recipe = db.relationship("Recipe", back_populates="detection_records")

    def to_dict(self):
        return {
            "id": self.id,
            "recipe_id": self.recipe_id,
            "recipe_name": self.recipe.name if self.recipe else None,
            "image_name": self.image_name,
            "original_image_path": self.original_image_path,
            "result_image_path": self.result_image_path,
            "result": self.result,
            "defect_count": self.defect_count,
            "max_defect_area": self.max_defect_area,
            "total_defect_area": self.total_defect_area,
            "outer_diameter": self.outer_diameter,
            "inner_diameter": self.inner_diameter,
            "center_offset": self.center_offset,
            "processing_time": self.processing_time,
            "reason": self.reason,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
