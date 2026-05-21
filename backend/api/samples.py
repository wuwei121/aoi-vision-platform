from flask import Blueprint, jsonify

from services.sample_service import SampleService

samples_bp = Blueprint("samples", __name__, url_prefix="/api/samples")


@samples_bp.get("")
def list_samples():
    samples = SampleService.list_samples()
    return jsonify({"items": [sample.to_dict() for sample in samples]})
