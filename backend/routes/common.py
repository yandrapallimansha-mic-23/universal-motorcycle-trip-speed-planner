from datetime import date, datetime
import hmac

from bson import ObjectId
from flask import current_app, request

from ..models.schemas import ApiError


def json_safe(value):
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, dict):
        return {
            ("id" if key == "_id" else key): json_safe(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    return value


def require_admin():
    expected = current_app.config.get("ADMIN_API_KEY", "")
    supplied = request.headers.get("X-Admin-Token", "")
    if not expected:
        raise ApiError(
            "Catalog administration is disabled; configure ADMIN_API_KEY.",
            503,
        )
    if not supplied or not hmac.compare_digest(supplied, expected):
        raise ApiError("A valid X-Admin-Token is required.", 401)
