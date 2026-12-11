import unittest

from backend.services.calculation_service import calculate_trip


class CalculationServiceTests(unittest.TestCase):
    def setUp(self):
        self.inputs = {
            "motorcycle": "Honda CB350",
            "distance_km": 240,
            "mechanical_condition": "Good",
            "air_conditions": "Normal",
            "fuel_price_per_litre": 105,
            "custom_mileage_kmpl": None,
        }
        self.motorcycle = {
            "model": "Honda CB350",
            "engine_cc": 350,
            "mileage": 30,
            "specifications": {},
        }

    def test_returns_three_profiles_and_expected_metrics(self):
        result = calculate_trip(self.inputs, self.motorcycle)

        self.assertEqual(len(result["comparisons"]), 3)
        self.assertEqual(
            [option["profile"] for option in result["comparisons"]],
            [
                "Fuel-Efficient / Sweet Spot",
                "Relaxed / Pillion",
                "Time-Saving",
            ],
        )
        self.assertGreater(result["comparisons"][0]["fuel_cost"], 0)
        self.assertGreater(result["comparisons"][0]["travel_duration_hours"], 0)

    def test_condition_and_wind_reduce_speed_and_mileage(self):
        unsafe_conditions = {
            **self.inputs,
            "mechanical_condition": "Poor",
            "air_conditions": "Strong",
        }
        result = calculate_trip(
            unsafe_conditions, self.motorcycle, maximum_speed_kmh=120
        )
        baseline = calculate_trip(self.inputs, self.motorcycle)
        self.assertLessEqual(
            max(item["estimated_speed_kmh"] for item in result["comparisons"]),
            60,
        )
        self.assertGreater(
            result["comparisons"][0]["fuel_consumption_litres"],
            baseline["comparisons"][0]["fuel_consumption_litres"],
        )

    def test_custom_mileage_overrides_motorcycle_base_mileage(self):
        custom = calculate_trip(
            {**self.inputs, "custom_mileage_kmpl": 40}, self.motorcycle
        )
        baseline = calculate_trip(self.inputs, self.motorcycle)
        self.assertLess(
            custom["comparisons"][0]["fuel_consumption_litres"],
            baseline["comparisons"][0]["fuel_consumption_litres"],
        )

    def test_custom_mileage_is_not_returned_as_catalogue_mileage(self):
        motorcycle = {**self.motorcycle, "mileage": None}

        result = calculate_trip(
            {**self.inputs, "custom_mileage_kmpl": 40}, motorcycle
        )

        self.assertNotIn("base_mileage_kmpl", result["bike"])
        self.assertEqual(
            result["comparisons"][0]["estimated_mileage_kmpl"], 38.8
        )

    def test_recommendations_respect_catalogue_top_speed(self):
        motorcycle = {
            **self.motorcycle,
            "specifications": {"top_speed_kmh": 60},
        }

        result = calculate_trip(self.inputs, motorcycle)

        self.assertLessEqual(
            max(item["estimated_speed_kmh"] for item in result["comparisons"]),
            48,
        )

    def test_missing_motorcycle_mileage_requires_custom_value(self):
        motorcycle = {**self.motorcycle, "mileage": None}
        with self.assertRaisesRegex(ValueError, "custom_mileage_kmpl"):
            calculate_trip(self.inputs, motorcycle)

    def test_boolean_catalogue_values_are_not_accepted_as_numeric_specs(self):
        cases = (
            ({**self.motorcycle, "engine_cc": True}, "engine_cc"),
            ({**self.motorcycle, "mileage": True}, "custom_mileage_kmpl"),
        )
        for motorcycle, error in cases:
            with self.subTest(field=error):
                with self.assertRaisesRegex(ValueError, error):
                    calculate_trip(self.inputs, motorcycle)

    def test_time_saving_profile_reports_time_saved_or_speed_cap(self):
        uncapped = calculate_trip(self.inputs, self.motorcycle)
        capped = calculate_trip(self.inputs, self.motorcycle, maximum_speed_kmh=60)

        self.assertGreater(
            uncapped["comparisons"][2]["time_difference_hours"], 0
        )
        self.assertIn("faster", uncapped["comparisons"][2]["time_difference"])
        self.assertEqual(
            capped["comparisons"][2]["time_difference_hours"], 0
        )
        self.assertEqual(
            capped["comparisons"][2]["time_difference"],
            "No time saved at the current speed cap",
        )


if __name__ == "__main__":
    unittest.main()
