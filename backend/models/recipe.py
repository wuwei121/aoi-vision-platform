from datetime import datetime

from .database import db


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    product_type = db.Column(db.String(100), nullable=False)
    max_defect_count = db.Column(db.Integer, nullable=False, default=0)
    max_single_defect_area = db.Column(db.Float, nullable=False, default=0)
    max_total_defect_area = db.Column(db.Float, nullable=False, default=0)
    outer_diameter_min = db.Column(db.Float, nullable=True)
    outer_diameter_max = db.Column(db.Float, nullable=True)
    inner_diameter_min = db.Column(db.Float, nullable=True)
    inner_diameter_max = db.Column(db.Float, nullable=True)
    pixel_per_mm = db.Column(db.Float, nullable=False, default=1)
    sensitivity = db.Column(db.Float, nullable=False, default=0.5)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    detection_records = db.relationship(
        "DetectionRecord", back_populates="recipe", passive_deletes=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "product_type": self.product_type,
            "max_defect_count": self.max_defect_count,
            "max_single_defect_area": self.max_single_defect_area,
            "max_total_defect_area": self.max_total_defect_area,
            "outer_diameter_min": self.outer_diameter_min,
            "outer_diameter_max": self.outer_diameter_max,
            "inner_diameter_min": self.inner_diameter_min,
            "inner_diameter_max": self.inner_diameter_max,
            "pixel_per_mm": self.pixel_per_mm,
            "sensitivity": self.sensitivity,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
