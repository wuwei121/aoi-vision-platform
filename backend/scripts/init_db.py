import sys
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from app.config import Config  # noqa: E402
from models import DetectionRecord, Recipe, SampleImage  # noqa: F401,E402
from models.database import db  # noqa: E402


def ensure_database_exists():
    url = make_url(Config.SQLALCHEMY_DATABASE_URI)
    database_name = url.database
    if not database_name:
        raise RuntimeError("Database name is missing. Set DB_NAME or DATABASE_URL in backend/.env.")

    server_url = url.set(database=None)
    engine = create_engine(server_url)
    with engine.connect() as connection:
        connection.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{database_name}` "
                "DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_unicode_ci"
            )
        )
    engine.dispose()


def main():
    ensure_database_exists()
    app = create_app()
    with app.app_context():
        db.create_all()
    print("Database and tables are ready.")


if __name__ == "__main__":
    main()
