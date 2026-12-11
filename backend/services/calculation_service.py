import math


CONDITION_MULTIPLIERS = {"Good": 1.0, "Average": 0.88, "Poor": 0.72}
WIND_MULTIPLIERS = {"None": 1.0, "Normal": 0.97, "Strong": 0.88}
DEFAULT_SWEET_SPOT_SPEEDS = {
    "up_to_125_cc": 55,
    "126_to_250_cc": 65,
    "251_to_500_cc": 72,
    "over_500_cc": 78,
}


def _number_from(mapping, keys):
    for key in keys:
        value = mapping.get(key)
        if (
            not isinstance(value, bool)
            and isinstance(value, (int, float))
            and math.isfinite(value)
            and value > 0
        ):
            return float(value)
    return None


def _duration(hours):
    total_minutes = round(hours * 60)
    return f"{total_minutes // 60}h {total_minutes % 60:02d}m"


def _baseline_speed(engine_cc, specifications):
    specified = _number_from(
        specifications,
        ("sweet_spot_speed_kmh", "sweet_spot_speed_kph", "sweet_spot_speed"),
    )
    if specified:
        return specified
    if engine_cc <= 125:
        return float(DEFAULT_SWEET_SPOT_SPEEDS["up_to_125_cc"])
    if engine_cc <= 250:
        return float(DEFAULT_SWEET_SPOT_SPEEDS["126_to_250_cc"])
    if engine_cc <= 500:
        return float(DEFAULT_SWEET_SPOT_SPEEDS["251_to_500_cc"])
    return float(DEFAULT_SWEET_SPOT_SPEEDS["over_500_cc"])


def calculate_trip(inputs, motorcycle, maximum_speed_kmh=80):
    specifications = motorcycle.get("specifications") or {}
    if not isinstance(specifications, dict):
        raise ValueError("The selected motorcycle has invalid specifications.")
    engine_cc = _number_from(motorcycle, ("engine_cc", "cc", "displacement_cc"))
    if engine_cc is None or engine_cc > 3000:
        raise ValueError("The selected motorcycle has no valid engine_cc value.")

    catalogue_mileage = _number_from(
        motorcycle, ("mileage", "base_mileage_kmpl", "base_mileage")
    ) or _number_from(
        specifications, ("mileage", "base_mileage_kmpl", "base_mileage")
    )
    base_mileage = (
        inputs["custom_mileage_kmpl"]
        if inputs["custom_mileage_kmpl"] is not None
        else catalogue_mileage
    )
    if base_mileage is None:
        raise ValueError(
            "The selected motorcycle has no catalogue mileage; provide custom_mileage_kmpl."
        )
    if base_mileage > 200:
        raise ValueError("The selected motorcycle has an invalid catalogue mileage.")

    base_speed = _baseline_speed(engine_cc, specifications)
    condition = inputs["mechanical_condition"]
    air = inputs["air_conditions"]
    if not math.isfinite(maximum_speed_kmh) or maximum_speed_kmh <= 0:
        raise ValueError("The configured recommended speed limit must be positive.")
    safe_limit = min(maximum_speed_kmh, 80.0)
    top_speed = _number_from(
        specifications,
        ("top_speed_kmh", "top_speed_kph", "top_speed", "maximum_speed"),
    )
    if top_speed is not None:
        if top_speed < 20:
            raise ValueError("The selected motorcycle has an invalid top speed.")
        safe_limit = min(safe_limit, top_speed * 0.8)
    if engine_cc < 125:
        safe_limit = min(safe_limit, 60.0)
    if condition == "Poor":
        safe_limit = min(safe_limit, 60.0)
    if air == "Strong":
        safe_limit = min(safe_limit, 65.0)

    sweet_speed = min(base_speed, safe_limit)
    speeds = (
        ("Fuel-Efficient / Sweet Spot", sweet_speed),
        ("Relaxed / Pillion", min(max(35.0, sweet_speed * 0.88), safe_limit)),
        ("Time-Saving", min(sweet_speed * 1.12, safe_limit)),
    )
    weather_adjusted_mileage = (
        base_mileage
        * CONDITION_MULTIPLIERS[condition]
        * WIND_MULTIPLIERS[air]
    )
    results = []
    for profile, speed in speeds:
        speed_factor = max(0.75, 1.0 - 0.0007 * (speed - sweet_speed) ** 2)
        mileage = weather_adjusted_mileage * speed_factor
        fuel = inputs["distance_km"] / mileage
        cost = fuel * inputs["fuel_price_per_litre"]
        duration_hours = inputs["distance_km"] / speed
        results.append(
            {
                "profile": profile,
                "estimated_speed_kmh": round(speed, 1),
                "estimated_mileage_kmpl": round(mileage, 2),
                "fuel_consumption_litres": round(fuel, 2),
                "fuel_required_litres": round(fuel * 1.1, 2),
                "fuel_cost": round(cost, 2),
                "travel_duration": _duration(duration_hours),
                "travel_duration_hours": round(duration_hours, 3),
                "travel_duration_minutes": round(duration_hours * 60, 1),
            }
        )

    efficient, _, time_saving = results
    time_saved_hours = (
        efficient["travel_duration_hours"] - time_saving["travel_duration_hours"]
    )
    time_saving["time_difference"] = (
        _duration(time_saved_hours) + " faster"
        if time_saved_hours > 0
        else "No time saved at the current speed cap"
    )
    time_saving["time_difference_hours"] = round(time_saved_hours, 3)
    time_saving["additional_fuel_consumption"] = round(
        time_saving["fuel_consumption_litres"] - efficient["fuel_consumption_litres"],
        2,
    )
    time_saving["additional_fuel_cost"] = round(
        time_saving["fuel_cost"] - efficient["fuel_cost"], 2
    )

    bike = {**specifications, **{key: value for key, value in motorcycle.items() if key != "_id"}}
    bike["specifications"] = specifications
    if catalogue_mileage is not None:
        bike.setdefault("base_mileage_kmpl", catalogue_mileage)
    return {
        "bike": bike,
        "inputs": inputs,
        "comparisons": results,
        "estimated_fuel_consumption": efficient["fuel_consumption_litres"],
        "estimated_fuel_cost": efficient["fuel_cost"],
        "estimated_duration_hours": efficient["travel_duration_hours"],
        "created_at": None,
        "assumptions": {
            "condition_multipliers": CONDITION_MULTIPLIERS,
            "wind_multipliers": WIND_MULTIPLIERS,
            "default_sweet_spot_speed_kmh_by_engine_cc": DEFAULT_SWEET_SPOT_SPEEDS,
            "relaxed_speed_factor": 0.88,
            "time_saving_speed_factor": 1.12,
            "speed_efficiency_formula": (
                "mileage multiplier = max(0.75, 1 - 0.0007 * "
                "(speed_kmh - sweet_spot_kmh)^2)"
            ),
            "motorcycle_top_speed_cap_factor": 0.8,
            "fuel_reserve_percent": 10,
            "maximum_recommended_speed_kmh": safe_limit,
            "note": (
                "Speeds are conservative planning estimates, not route-specific "
                "legal limits. Follow posted limits and current conditions."
            ),
        },
    }
