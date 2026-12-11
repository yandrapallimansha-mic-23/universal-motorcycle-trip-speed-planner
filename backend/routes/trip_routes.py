from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request

from ..models.schemas import ApiError, parse_plan_payload, require_json_object
from ..services.calculation_service import calculate_trip
from .common import json_safe

trip_routes = Blueprint("trips", __name__, url_prefix="/api")


@trip_routes.post("/plan")
def plan_trip():
    payload = require_json_object(request)
    inputs = parse_plan_payload(payload)
    repository = current_app.extensions["repository"]
    try:
        motorcycle = repository.find_motorcycle(inputs["motorcycle"])
    except ValueError as error:
        raise ApiError(str(error), 409) from error
    if motorcycle is None:
        raise ApiError("Motorcycle not found in the catalogue.", 404)

    try:
        result = calculate_trip(
            inputs,
            motorcycle,
            current_app.config["MAX_RECOMMENDED_SPEED_KMH"],
        )
    except ValueError as error:
        raise ApiError(str(error), 422) from error

    created_at = datetime.now(timezone.utc)
    result["created_at"] = created_at
    trip_document = {
        "inputs": inputs,
        "bike": result["bike"],
        "comparisons": result["comparisons"],
        "estimated_fuel_consumption": result["estimated_fuel_consumption"],
        "estimated_fuel_cost": result["estimated_fuel_cost"],
        "estimated_duration_hours": result["estimated_duration_hours"],
        "assumptions": result["assumptions"],
        "created_at": created_at,
    }
    trip_id = repository.insert_trip(trip_document)
    response = {
        "trip_id": trip_id,
        **result,
    }
    return jsonify(json_safe(response)), 201


@trip_routes.get("/trips")
def trip_history():
    limit_value = request.args.get("limit", default="50")
    try:
        limit = int(limit_value)
    except ValueError:
        raise ApiError("'limit' must be an integer.") from None
    if not 1 <= limit <= 200:
        raise ApiError("'limit' must be between 1 and 200.")
    trips = current_app.extensions["repository"].list_trips(limit=limit)
    return jsonify(json_safe({"trips": trips}))


@trip_routes.get("/trips/<trip_id>")
def get_trip(trip_id):
    trip = current_app.extensions["repository"].get_trip(trip_id)
    if trip is None:
        raise ApiError("Trip not found.", 404)
    return jsonify(json_safe(trip))
