import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def _database_path():
    path = Path(os.environ.get(
        "RETAILINSIGHTS_DATABASE",
        str(PROJECT_ROOT / "database" / "retail_insights.db"),
    ))
    return path if path.is_absolute() else PROJECT_ROOT / path


class Config:
    DATABASE_PATH = str(_database_path())
    CORS_ORIGIN = os.environ.get("CORS_ORIGIN", "http://localhost:5173")
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    INITIALIZE_DATABASE = True
