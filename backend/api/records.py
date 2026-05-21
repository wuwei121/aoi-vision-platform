from flask import Blueprint, Response, jsonify, request

from services.record_service import RecordService

records_bp = Blueprint("records", __name__, url_prefix="/api/records")


@records_bp.get("")
def list_records():
    result = request.args.get("result")
    records = RecordService.list_records(result=result)
    return jsonify({"items": [record.to_dict() for record in records]})


@records_bp.get("/export")
def export_records():
    csv_content = RecordService.export_csv(result=request.args.get("result"))
    return Response(
        csv_content,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=aoi_detection_records.csv"},
    )


@records_bp.get("/<int:record_id>")
def get_record(record_id):
    record = RecordService.get_record(record_id)
    return jsonify(record.to_dict())


@records_bp.delete("/<int:record_id>")
def delete_record(record_id):
    RecordService.delete_record(record_id)
    return jsonify({"message": "deleted"})
