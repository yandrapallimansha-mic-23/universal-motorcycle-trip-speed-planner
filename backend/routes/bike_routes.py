from flask import Blueprint, current_app, jsonify, request

from ..models.schemas import ApiError, parse_motorcycle_payload, require_json_object
from .common import json_safe, require_admin

bike_routes = Blueprint("bikes", __name__, url_prefix="/api/bikes")


@bike_routes.get("")
def list_bikes():
    bikes = current_app.extensions["repository"].list_motorcycles()
    return jsonify(json_safe([_present_bike(bike) for bike in bikes]))


@bike_routes.get("/<path:bike_ref>")
def get_bike(bike_ref):
    repository = current_app.extensions["repository"]
    bike = repository.get_motorcycle(bike_ref)
    if bike is None:
        try:
            bike = repository.find_motorcycle(bike_ref)
        except ValueError as error:
            raise ApiError(str(error), 409) from error
    if bike is None:
        raise ApiError("Motorcycle not found in the catalogue.", 404)
    return jsonify(json_safe(_present_bike(bike)))


@bike_routes.post("")
def create_bike():
    require_admin()
    payload = require_json_object(request)
    motorcycle = parse_motorcycle_payload(payload)
    repository = current_app.extensions["repository"]
    if repository.find_motorcycle(motorcycle["model"]):
        raise ApiError("A motorcycle with that model already exists.", 409)
    bike = repository.insert_motorcycle(motorcycle)
    return jsonify(json_safe(_present_bike(bike))), 201


@bike_routes.patch("/<bike_id>")
def update_bike(bike_id):
    require_admin()
    updates = parse_motorcycle_payload(require_json_object(request), partial=True)
    repository = current_app.extensions["repository"]
    if repository.get_motorcycle(bike_id) is None:
        raise ApiError("Motorcycle not found in the catalogue.", 404)
    if "model" in updates:
        match = repository.find_motorcycle(updates["model"])
        if match and str(match.get("_id")) != bike_id:
            raise ApiError("A motorcycle with that model already exists.", 409)
    motorcycle = repository.update_motorcycle(bike_id, updates)
    return jsonify(json_safe(_present_bike(motorcycle)))


def _present_bike(bike):
    specifications = bike.get("specifications") or {}
    return {
        **specifications,
        **{key: value for key, value in bike.items() if key != "_id"},
        "_id": bike.get("_id"),
    }
