from pathlib import Path
from uuid import uuid4

from flask import abort, current_app, url_for
from werkzeug.utils import secure_filename

from models.database import db
from models.detection_record import DetectionRecord
from services.recipe_service import RecipeService
from vision.defect_detector import detect_defects


class DetectService:
    ALLOWED_EXTENSIONS = {".bmp", ".jpg", ".jpeg", ".png", ".tif", ".tiff"}

    @classmethod
    def detect(cls, image_file, recipe_id):
        if not image_file or not image_file.filename:
            abort(400, description="image file is required")
        if not recipe_id:
            abort(400, description="recipe_id is required")

        try:
            recipe = RecipeService.get_recipe(int(recipe_id))
        except ValueError:
            abort(400, description="recipe_id must be an integer")

        original_path, original_url, image_name = cls._save_upload(image_file)
        result_filename = f"{Path(original_path).stem}_result.png"
        result_path = Path(current_app.config["RESULT_FOLDER"]) / result_filename
        result_url = url_for("files.get_file", folder="results", filename=result_filename)

        try:
            detection = detect_defects(original_path, result_path, recipe)
        except ValueError as error:
            abort(400, description=str(error))

        record = DetectionRecord(
            recipe_id=recipe.id,
            image_name=image_name,
            original_image_path=original_url,
            result_image_path=result_url,
            result=detection["result"],
            defect_count=detection["defect_count"],
            max_defect_area=detection["max_defect_area"],
            total_defect_area=detection["total_defect_area"],
            outer_diameter=detection["outer_diameter"],
            inner_diameter=detection["inner_diameter"],
            center_offset=detection["center_offset"],
            processing_time=detection["processing_time"],
            reason=detection["reason"],
        )
        db.session.add(record)
        db.session.commit()

        return {
            "record_id": record.id,
            "recipe_id": recipe.id,
            "recipe_name": recipe.name,
            "image_name": image_name,
            "original_image_url": original_url,
            "result_image_url": result_url,
            **detection,
        }

    @classmethod
    def _save_upload(cls, image_file):
        original_name = secure_filename(image_file.filename)
        suffix = Path(original_name).suffix.lower()
        if suffix not in cls.ALLOWED_EXTENSIONS:
            abort(400, description="Unsupported image format")

        upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
        upload_folder.mkdir(parents=True, exist_ok=True)
        stored_name = f"{uuid4().hex}{suffix}"
        target_path = upload_folder / stored_name
        image_file.save(target_path)
        image_url = url_for("files.get_file", folder="originals", filename=stored_name)
        return target_path, image_url, original_name
