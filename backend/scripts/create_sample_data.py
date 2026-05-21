import sys
from datetime import datetime, timedelta
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from models import DetectionRecord, Recipe, SampleImage  # noqa: E402
from models.database import db  # noqa: E402
from vision.defect_detector import detect_defects  # noqa: E402


SAMPLE_DIR = BACKEND_DIR / "static" / "samples"
RESULT_DIR = BACKEND_DIR / "storage" / "results"


DEFAULT_RECIPES = [
    {
        "name": "金属垫片标准检测",
        "product_type": "metal_washer",
        "max_defect_count": 2,
        "max_single_defect_area": 1.2,
        "max_total_defect_area": 2.5,
        "outer_diameter_min": 19.5,
        "outer_diameter_max": 20.6,
        "inner_diameter_min": 7.3,
        "inner_diameter_max": 8.2,
        "pixel_per_mm": 15,
        "sensitivity": 0.68,
    },
    {
        "name": "PCB表面缺陷检测",
        "product_type": "pcb",
        "max_defect_count": 1,
        "max_single_defect_area": 0.8,
        "max_total_defect_area": 1.5,
        "outer_diameter_min": None,
        "outer_diameter_max": None,
        "inner_diameter_min": None,
        "inner_diameter_max": None,
        "pixel_per_mm": 28,
        "sensitivity": 0.76,
    },
    {
        "name": "通用表面缺陷检测",
        "product_type": "general_surface",
        "max_defect_count": 3,
        "max_single_defect_area": 2.0,
        "max_total_defect_area": 4.5,
        "outer_diameter_min": None,
        "outer_diameter_max": None,
        "inner_diameter_min": None,
        "inner_diameter_max": None,
        "pixel_per_mm": 35,
        "sensitivity": 0.6,
    },
]


def upsert_recipes():
    recipes = {}
    for payload in DEFAULT_RECIPES:
        recipe = Recipe.query.filter_by(name=payload["name"]).first()
        if not recipe:
            recipe = Recipe(**payload)
            db.session.add(recipe)
        else:
            for key, value in payload.items():
                setattr(recipe, key, value)
        recipes[payload["name"]] = recipe
    db.session.flush()
    return recipes


def create_records(recipes):
    if DetectionRecord.query.count() > 0:
        return

    now = datetime.utcnow()
    seed_items = [
        (recipes["金属垫片标准检测"], "washer_001.png", 5),
        (recipes["金属垫片标准检测"], "washer_002.png", 4),
        (recipes["PCB表面缺陷检测"], "pcb_001.png", 3),
        (recipes["通用表面缺陷检测"], "surface_001.png", 2),
    ]
    records = []
    RESULT_DIR.mkdir(parents=True, exist_ok=True)
    for recipe, image_name, hours_ago in seed_items:
        source_path = SAMPLE_DIR / image_name
        result_filename = f"seed_{Path(image_name).stem}_result.png"
        result_path = RESULT_DIR / result_filename
        detection = detect_defects(source_path, result_path, recipe)
        records.append(
            DetectionRecord(
                recipe=recipe,
                image_name=image_name,
                original_image_path=f"/api/files/samples/{image_name}",
                result_image_path=f"/api/files/results/{result_filename}",
                result=detection["result"],
                defect_count=detection["defect_count"],
                max_defect_area=detection["max_defect_area"],
                total_defect_area=detection["total_defect_area"],
                outer_diameter=detection["outer_diameter"],
                inner_diameter=detection["inner_diameter"],
                center_offset=detection["center_offset"],
                processing_time=detection["processing_time"],
                reason=detection["reason"],
                created_at=now - timedelta(hours=hours_ago),
            )
        )
    db.session.add_all(records)


def create_samples():
    samples = [
        {
            "name": "金属垫片 OK 样例",
            "image_path": "/api/files/samples/washer_001.png",
            "product_type": "metal_washer",
            "label": "OK",
            "description": "标准垫片样例，尺寸和表面状态正常。",
        },
        {
            "name": "金属垫片 NG 样例",
            "image_path": "/api/files/samples/washer_002.png",
            "product_type": "metal_washer",
            "label": "NG",
            "description": "模拟表面划伤和局部脏污。",
        },
        {
            "name": "PCB 表面 NG 样例",
            "image_path": "/api/files/samples/pcb_001.png",
            "product_type": "pcb",
            "label": "NG",
            "description": "模拟 PCB 表面脏污、划痕或露铜缺陷。",
        },
        {
            "name": "通用表面 NG 样例",
            "image_path": "/api/files/samples/surface_001.png",
            "product_type": "general_surface",
            "label": "NG",
            "description": "模拟通用金属/塑胶表面的划伤、污点和亮斑。",
        },
    ]
    for payload in samples:
        sample = SampleImage.query.filter_by(name=payload["name"]).first()
        if not sample:
            db.session.add(SampleImage(**payload))
        else:
            for key, value in payload.items():
                setattr(sample, key, value)


def main():
    app = create_app()
    with app.app_context():
        db.create_all()
        recipes = upsert_recipes()
        create_records(recipes)
        create_samples()
        db.session.commit()
    print("Sample recipes, records, and sample images are ready.")


if __name__ == "__main__":
    main()
