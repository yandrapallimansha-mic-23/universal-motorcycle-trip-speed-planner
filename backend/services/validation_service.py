import math

import pandas as pd


def analyze_validations(records):
    rows = []
    for record in records:
        row = dict(record)
        for field in (
            "estimated_fuel_consumption",
            "actual_fuel_consumption",
            "estimated_fuel_cost",
            "actual_fuel_cost",
            "estimated_duration_hours",
            "actual_duration_hours",
            "distance_km",
        ):
            if isinstance(row.get(field), bool):
                row[field] = math.nan
                continue
            try:
                value = float(row.get(field))
            except (TypeError, ValueError):
                row[field] = math.nan
            else:
                row[field] = value if math.isfinite(value) and value > 0 else math.nan
        rows.append(row)

    frame = pd.DataFrame(rows)
    if frame.empty:
        return {
            "records": [],
            "mape_percent": None,
            "accuracy_percent": None,
            "valid_fuel_comparisons": 0,
        }

    required = {"estimated_fuel_consumption", "actual_fuel_consumption"}
    if not required.issubset(frame.columns):
        valid = pd.DataFrame()
    else:
        valid = frame.dropna(subset=list(required))
        valid = valid[valid["actual_fuel_consumption"] > 0]

    if valid.empty:
        mape = None
        accuracy = None
    else:
        errors = (
            (valid["actual_fuel_consumption"] - valid["estimated_fuel_consumption"])
            .abs()
            .div(valid["actual_fuel_consumption"])
        )
        mape = round(float(errors.mean() * 100), 2)
        accuracy = round(max(0.0, 100.0 - mape), 2)

    return {
        "records": records,
        "mape_percent": mape,
        "accuracy_percent": accuracy,
        "valid_fuel_comparisons": int(len(valid)),
    }


def compare_actual_trip(trip, actual):
    efficient = next(
        (
            option
            for option in trip.get("comparisons", [])
            if option.get("profile") == "Fuel-Efficient / Sweet Spot"
        ),
        None,
    )
    if efficient is None:
        raise ValueError("The saved trip does not contain a fuel-efficient estimate.")

    estimated_fuel = float(efficient["fuel_consumption_litres"])
    actual_fuel = actual["actual_fuel_consumption"]
    absolute_fuel_difference = abs(actual_fuel - estimated_fuel)
    variance = round(absolute_fuel_difference / actual_fuel * 100, 2)
    estimated_distance = trip["inputs"]["distance_km"]
    actual_distance = actual.get("actual_distance_km")

    result = {
        "trip_id": actual["trip_id"],
        "motorcycle": trip["bike"]["model"],
        "mechanical_condition": trip["inputs"]["mechanical_condition"],
        "air_conditions": trip["inputs"]["air_conditions"],
        "distance_km": actual_distance or estimated_distance,
        "profile": efficient["profile"],
        "estimated_fuel_consumption": estimated_fuel,
        "estimated_fuel_litres": estimated_fuel,
        "actual_fuel_consumption": actual_fuel,
        "actual_fuel_litres": actual_fuel,
        "fuel_difference_litres": round(absolute_fuel_difference, 2),
        "variance_percent": variance,
        "estimated_fuel_cost": efficient["fuel_cost"],
        "created_at": None,
    }
    if "actual_fuel_cost" in actual:
        result["actual_fuel_cost"] = actual["actual_fuel_cost"]
        result["fuel_cost_difference"] = round(
            abs(actual["actual_fuel_cost"] - efficient["fuel_cost"]), 2
        )
        result["fuel_cost_error_percent"] = round(
            result["fuel_cost_difference"] / actual["actual_fuel_cost"] * 100, 2
        )
    if actual_distance is not None:
        result.update(
            {
                "estimated_distance_km": estimated_distance,
                "actual_distance_km": actual_distance,
                "distance_difference_km": round(
                    abs(actual_distance - estimated_distance), 2
                ),
                "distance_error_percent": round(
                    abs(actual_distance - estimated_distance) / actual_distance * 100,
                    2,
                ),
            }
        )
    if "actual_duration_hours" in actual:
        estimated_duration = efficient["travel_duration_hours"]
        result.update(
            {
                "estimated_duration_hours": estimated_duration,
                "actual_duration_hours": actual["actual_duration_hours"],
                "duration_difference_hours": round(
                    abs(actual["actual_duration_hours"] - estimated_duration), 3
                ),
                "duration_error_percent": round(
                    abs(actual["actual_duration_hours"] - estimated_duration)
                    / actual["actual_duration_hours"]
                    * 100,
                    2,
                ),
            }
        )
    return result
