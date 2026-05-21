from .dashboard import dashboard_bp
from .detect import detect_bp
from .files import files_bp
from .health import health_bp
from .recipes import recipes_bp
from .records import records_bp
from .samples import samples_bp


def register_blueprints(app):
    app.register_blueprint(health_bp)
    app.register_blueprint(detect_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(recipes_bp)
    app.register_blueprint(records_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(samples_bp)
