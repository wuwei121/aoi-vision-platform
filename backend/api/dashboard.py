from flask import Blueprint, jsonify

from services.dashboard_service import DashboardService

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@dashboard_bp.get("/summary")
def get_summary():
    return jsonify(DashboardService.get_summary())


@dashboard_bp.get("/charts")
def get_charts():
    return jsonify(DashboardService.get_charts())
