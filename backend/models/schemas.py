import math
from datetime import date
from urllib.parse import urlparse


class ApiError(Exception):
    def __init__(self, message, status_code=400, details=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details


def require_json_object(request):
    payload = request.get_json()
    if not isinstance(payload, dict):
        raise ApiError("The request body must be a JSON object.")
    return payload


def _number(payload, field, *, required=True, maximum=None):
    value = payload.get(field)
    if value is None or value == "":
        if required:
            raise ApiError(f"'{field}' is required.")
        return None
    if isinstance(value, bool):
        raise ApiError(f"'{field}' must be a number.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ApiError(f"'{field}' must be a number.") from None
    if not math.isfinite(number):
        raise ApiError(f"'{field}' must be a finite number.")
    if number <= 0:
        raise ApiError(f"'{field}' must be greater than zero.")
    if maximum is not None and number > maximum:
        raise ApiError(f"'{field}' must not exceed {maximum}.")
    return number


def parse_plan_payload(payload):
    motorcycle = payload.get("motorcycle")
    if not isinstance(motorcycle, str) or not motorcycle.strip():
        raise ApiError("'motorcycle' is required and must be a non-empty string.")

    condition = payload.get("mechanical_condition")
    allowed_conditions = {"good": "Good", "average": "Average", "poor": "Poor"}
    if not isinstance(condition, str) or condition.casefold() not in allowed_conditions:
        raise ApiError("'mechanical_condition' must be Good, Average, or Poor.")

    air_conditions = payload.get("air_conditions")
    allowed_air_conditions = {"normal": "Normal", "strong": "Strong", "none": "None"}
    if (
        not isinstance(air_conditions, str)
        or air_conditions.casefold() not in allowed_air_conditions
    ):
        raise ApiError("'air_conditions' must be Normal, Strong, or None.")

    return {
        "motorcycle": motorcycle.strip(),
        "distance_km": _number(payload, "distance_km", maximum=100000),
        "mechanical_condition": allowed_conditions[condition.casefold()],
        "air_conditions": allowed_air_conditions[air_conditions.casefold()],
        "fuel_price_per_litre": _number(
            payload, "fuel_price_per_litre", maximum=1000000
        ),
        "custom_mileage_kmpl": _number(
            payload, "custom_mileage_kmpl", required=False, maximum=200
        ),
    }


def parse_actual_payload(payload):
    trip_id = payload.get("trip_id")
    if not isinstance(trip_id, str) or not trip_id.strip():
        raise ApiError("'trip_id' is required when submitting actual trip values.")

    actual_fuel = payload.get(
        "actual_fuel_consumption",
        payload.get("actual_fuel_litres", payload.get("actual_fuel_liters")),
    )
    actual_values = {"actual_fuel_consumption": actual_fuel}
    if actual_fuel is None:
        raise ApiError("'actual_fuel_consumption' is required.")

    actual_values["actual_fuel_consumption"] = _number(
        actual_values, "actual_fuel_consumption", maximum=100000
    )
    if "actual_distance_km" in payload:
        actual_values["actual_distance_km"] = _number(
            payload, "actual_distance_km", maximum=100000
        )
    if "actual_duration_hours" in payload:
        actual_values["actual_duration_hours"] = _number(
            payload, "actual_duration_hours", maximum=100000
        )
    if "actual_fuel_cost" in payload:
        actual_values["actual_fuel_cost"] = _number(
            payload, "actual_fuel_cost", maximum=100000000
        )
    return {"trip_id": trip_id.strip(), **actual_values}


def parse_motorcycle_payload(payload, *, partial=False):
    model = payload.get("model")
    if not partial and (not isinstance(model, str) or not model.strip()):
        raise ApiError("'model' is required and must be a non-empty string.")
    if partial and model is not None and (
        not isinstance(model, str) or not model.strip()
    ):
        raise ApiError("'model' must be a non-empty string.")

    result = {}
    if model is not None:
        result["model"] = model.strip()
    if "engine_cc" in payload or not partial:
        result["engine_cc"] = _number(payload, "engine_cc", maximum=3000)
    if "mileage" in payload or not partial:
        result["mileage"] = _number(
            payload, "mileage", required=False, maximum=200
        )
    if "specifications" in payload:
        if not isinstance(payload["specifications"], dict):
            raise ApiError("'specifications' must be a JSON object.")
        specifications = dict(payload["specifications"])
        for field, maximum in (
            ("fuel_tank_capacity_l", 100),
            ("top_speed_kmh", 400),
            ("sweet_spot_speed_kmh", 200),
        ):
            if field in specifications and specifications[field] is not None:
                specifications[field] = _number(
                    specifications, field, maximum=maximum
                )
        for field in ("max_power", "max_torque", "manufacturer_claimed_mileage"):
            value = specifications.get(field)
            if value is not None and (
                not isinstance(value, str) or not value.strip() or len(value) > 120
            ):
                raise ApiError(f"'specifications.{field}' must be a non-empty string.")
        result["specifications"] = specifications
    for field in ("brand", "category", "verification_notes"):
        if field in payload:
            value = payload[field]
            if not isinstance(value, str) or not value.strip():
                raise ApiError(f"'{field}' must be a non-empty string.")
            if field == "verification_notes" and len(value) > 500:
                raise ApiError("'verification_notes' must not exceed 500 characters.")
            result[field] = value.strip()
    for field in ("image_url", "data_source_url"):
        if field in payload:
            value = payload[field]
            if value is None and field == "image_url":
                result[field] = None
                continue
            if not isinstance(value, str):
                raise ApiError(f"'{field}' must be an HTTPS URL.")
            parsed_url = urlparse(value.strip())
            if parsed_url.scheme != "https" or not parsed_url.netloc:
                raise ApiError(f"'{field}' must be an HTTPS URL.")
            result[field] = value.strip()
    if "data_source_urls" in payload:
        urls = payload["data_source_urls"]
        if not isinstance(urls, list) or not urls:
            raise ApiError("'data_source_urls' must be a non-empty array of HTTPS URLs.")
        normalized_urls = []
        for value in urls:
            if not isinstance(value, str):
                raise ApiError("'data_source_urls' must contain HTTPS URLs.")
            parsed_url = urlparse(value.strip())
            if parsed_url.scheme != "https" or not parsed_url.netloc:
                raise ApiError("'data_source_urls' must contain HTTPS URLs.")
            normalized_urls.append(value.strip())
        result["data_source_urls"] = normalized_urls
        result.setdefault("data_source_url", normalized_urls[0])
    if "verification_status" in payload:
        status = payload["verification_status"]
        if not isinstance(status, str) or status not in {
            "verified",
            "partial",
            "unverified",
        }:
            raise ApiError(
                "'verification_status' must be verified, partial, or unverified."
            )
        if status == "verified" and not (
            result.get("data_source_url") or result.get("data_source_urls")
        ):
            raise ApiError("'data_source_url' is required for verified records.")
        result["verification_status"] = status
    if "source_verified_at" in payload:
        verified_at = payload["source_verified_at"]
        if not isinstance(verified_at, str):
            raise ApiError("'source_verified_at' must be an ISO date.")
        try:
            date.fromisoformat(verified_at)
        except ValueError:
            raise ApiError("'source_verified_at' must be an ISO date.") from None
        result["source_verified_at"] = verified_at
    if not partial:
        result.setdefault("specifications", {})
    if partial and not result:
        raise ApiError("At least one supported motorcycle field is required.")
    return result
