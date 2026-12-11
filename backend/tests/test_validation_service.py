import unittest

from backend.services.validation_service import analyze_validations, compare_actual_trip


class ValidationServiceTests(unittest.TestCase):
    def test_dataframe_mape_uses_only_valid_actual_fuel_values(self):
        result = analyze_validations(
            [
                {"estimated_fuel_consumption": 10, "actual_fuel_consumption": 12},
                {"estimated_fuel_consumption": 10, "actual_fuel_consumption": None},
                {"estimated_fuel_consumption": 8, "actual_fuel_consumption": 10},
            ]
        )

        self.assertEqual(result["valid_fuel_comparisons"], 2)
        self.assertEqual(result["mape_percent"], 18.33)
        self.assertEqual(result["accuracy_percent"], 81.67)

    def test_empty_validation_history_has_no_fabricated_metrics(self):
        result = analyze_validations([])

        self.assertEqual(result["records"], [])
        self.assertIsNone(result["mape_percent"])
        self.assertIsNone(result["accuracy_percent"])

    def test_compare_actual_trip_records_fuel_difference(self):
        trip = {
            "bike": {"model": "Honda CB350"},
            "inputs": {
                "distance_km": 240,
                "mechanical_condition": "Good",
                "air_conditions": "Normal",
            },
            "comparisons": [
                {
                    "profile": "Fuel-Efficient / Sweet Spot",
                    "fuel_consumption_litres": 10,
                    "fuel_cost": 1000,
                    "travel_duration_hours": 4,
                }
            ],
        }
        record = compare_actual_trip(
            trip, {"trip_id": "trip-1", "actual_fuel_consumption": 12}
        )

        self.assertEqual(record["fuel_difference_litres"], 2)
        self.assertEqual(record["variance_percent"], 16.67)


if __name__ == "__main__":
    unittest.main()
