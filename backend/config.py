import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")


class Config:
    MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
    MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "motorcycle_trip_planner")
    ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "")
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]
    MAX_RECOMMENDED_SPEED_KMH = float(
        os.getenv("MAX_RECOMMENDED_SPEED_KMH", "80")
    )
    MONGODB_SERVER_SELECTION_TIMEOUT_MS = int(
        os.getenv("MONGODB_SERVER_SELECTION_TIMEOUT_MS", "5000")
    )
