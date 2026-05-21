from flask import Blueprint, jsonify, request

from services.detect_service import DetectService

detect_bp = Blueprint("detect", __name__, url_prefix="/api")


@detect_bp.post("/detect")
def detect_image():
    result = DetectService.detect(
        image_file=request.files.get("image"),
        recipe_id=request.form.get("recipe_id"),
    )
    return jsonify(result)
