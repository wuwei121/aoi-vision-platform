from flask import Blueprint, abort, current_app, send_from_directory

files_bp = Blueprint("files", __name__, url_prefix="/api/files")


@files_bp.get("/<folder>/<path:filename>")
def get_file(folder, filename):
    folder_map = {
        "originals": current_app.config["UPLOAD_FOLDER"],
        "results": current_app.config["RESULT_FOLDER"],
        "samples": current_app.config["SAMPLE_FOLDER"],
    }
    target_folder = folder_map.get(folder)
    if not target_folder:
        abort(404, description="File folder not found")
    return send_from_directory(target_folder, filename)
