from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request

from ..models.schemas import ApiError, parse_actual_payload, require_json_object
from ..services.validation_service import analyze_validations, compare_actual_trip
from .common import json_safe

validation_routes = Blueprint("validations", __name__, url_prefix="/api")
ACTUAL_FIELDS = {
    "actual_fuel_consumption",
    "actual_fuel_litres",
    "actual_fuel_liters",
}


@validation_routes.post("/validate")
def validate_trip():
    payload = require_json_object(request)
    repository = current_app.extensions["repository"]
    if not ACTUAL_FIELDS.intersection(payload):
        analysis = analyze_validations(repository.list_validations(limit=500))
        return jsonify(json_safe(analysis))

    actual = parse_actual_payload(payload)
    trip = repository.get_trip(actual["trip_id"])
    if trip is None:
        raise ApiError("Trip not found. Submit a trip_id returned by /api/plan.", 404)
    try:
        record = compare_actual_trip(trip, actual)
    except (KeyError, ValueError) as error:
        raise ApiError(str(error), 422) from error

    record["created_at"] = datetime.now(timezone.utc)
    record["actual_values"] = actual
    record_id = repository.insert_validation(record)
    record["_id"] = record_id
    analysis = analyze_validations(
        repository.list_validations(trip_id=actual["trip_id"], limit=500)
    )
    return jsonify(
        json_safe(
            {
                **analysis,
                "validation_id": record_id,
                "validation": record,
            }
        )
    ), 201


@validation_routes.get("/validations")
def validation_history():
    analysis = analyze_validations(
        current_app.extensions["repository"].list_validations(limit=500)
    )
    return jsonify(json_safe(analysis))
