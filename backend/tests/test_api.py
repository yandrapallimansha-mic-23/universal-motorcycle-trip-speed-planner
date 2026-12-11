import unittest

from backend.app import create_app


class FakeRepository:
    def __init__(self):
        self.motorcycles = [
            {
                "_id": "bike-1",
                "model": "Honda CB350",
                "engine_cc": 350,
                "mileage": 30,
                "specifications": {},
            }
        ]
        self.trips = {}
        self.validations = []

    def ping(self):
        return True

    def list_motorcycles(self):
        return self.motorcycles

    def get_motorcycle(self, motorcycle_id):
        return next(
            (
                bike
                for bike in self.motorcycles
                if bike.get("_id") == motorcycle_id
            ),
            None,
        )

    def find_motorcycle(self, model_or_cc):
        return next(
            (
                bike
                for bike in self.motorcycles
                if bike["model"].casefold() == model_or_cc.casefold()
            ),
            None,
        )

    def insert_trip(self, trip):
        self.trips["trip-1"] = trip
        return "trip-1"

    def insert_motorcycle(self, motorcycle):
        bike = {"_id": "bike-2", **motorcycle}
        self.motorcycles.append(bike)
        return bike

    def update_motorcycle(self, motorcycle_id, updates):
        bike = self.get_motorcycle(motorcycle_id)
        if bike is not None:
            bike.update(updates)
        return bike

    def get_trip(self, trip_id):
        return self.trips.get(trip_id)

    def list_trips(self, limit=50):
        return list(self.trips.values())[:limit]

    def insert_validation(self, validation):
        self.validations.append(validation)
        return "validation-1"

    def list_validations(self, trip_id=None, limit=500):
        return [
            row
            for row in self.validations
            if trip_id is None or row["trip_id"] == trip_id
        ][:limit]


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeRepository()
        self.client = create_app(
            {"TESTING": True, "MAX_RECOMMENDED_SPEED_KMH": 80},
            repository=self.repository,
        ).test_client()

    def test_health_and_bike_list(self):
        self.assertEqual(self.client.get("/api/health").status_code, 200)
        response = self.client.get("/api/bikes")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()[0]["model"], "Honda CB350")

    def test_plan_and_validate_round_trip(self):
        plan = self.client.post(
            "/api/plan",
            json={
                "motorcycle": "Honda CB350",
                "distance_km": 240,
                "mechanical_condition": "Good",
                "air_conditions": "Normal",
                "fuel_price_per_litre": 105,
            },
        )
        self.assertEqual(plan.status_code, 201)
        self.assertEqual(len(plan.get_json()["comparisons"]), 3)

        validation = self.client.post(
            "/api/validate",
            json={"trip_id": "trip-1", "actual_fuel_consumption": 12},
        )
        self.assertEqual(validation.status_code, 201)
        self.assertEqual(validation.get_json()["records"][0]["actual_fuel_litres"], 12)

    def test_invalid_inputs_and_unknown_motorcycle_return_json_errors(self):
        invalid = self.client.post("/api/plan", json={"motorcycle": "Honda CB350"})
        self.assertEqual(invalid.status_code, 400)
        self.assertIn("error", invalid.get_json())

        unknown = self.client.post(
            "/api/plan",
            json={
                "motorcycle": "Unknown model",
                "distance_km": 100,
                "mechanical_condition": "Good",
                "air_conditions": "Normal",
                "fuel_price_per_litre": 100,
            },
        )
        self.assertEqual(unknown.status_code, 404)

    def test_validate_without_actual_values_returns_history_for_frontend(self):
        response = self.client.post("/api/validate", json={})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["records"], [])
        self.assertIsNone(response.get_json()["mape_percent"])

    def test_missing_database_configuration_returns_service_unavailable(self):
        client = create_app(
            {"TESTING": True, "MONGODB_URI": ""}
        ).test_client()

        response = client.get("/api/bikes")
        self.assertEqual(response.status_code, 503)
        self.assertIn("MONGODB_URI", response.get_json()["message"])
        health = client.get("/api/health")
        self.assertEqual(health.status_code, 503)

    def test_catalogue_writes_are_disabled_without_admin_key(self):
        client = create_app(
            {"TESTING": True, "ADMIN_API_KEY": ""},
            repository=self.repository,
        ).test_client()

        response = client.post(
            "/api/bikes",
            json={"model": "Honda CB350", "engine_cc": 350, "mileage": 30},
        )
        self.assertEqual(response.status_code, 503)

    def test_admin_can_insert_and_update_catalogue_records(self):
        client = create_app(
            {"TESTING": True, "ADMIN_API_KEY": "test-key"},
            repository=self.repository,
        ).test_client()

        created = client.post(
            "/api/bikes",
            headers={"X-Admin-Token": "test-key"},
            json={
                "model": "Ducati Scrambler",
                "engine_cc": 400,
                "mileage": 25,
            },
        )
        self.assertEqual(created.status_code, 201)
        bike_id = created.get_json()["id"]

        updated = client.patch(
            f"/api/bikes/{bike_id}",
            headers={"X-Admin-Token": "test-key"},
            json={"mileage": 27},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["mileage"], 27)

    def test_verified_motorcycle_can_omit_unpublished_mileage(self):
        client = create_app(
            {"TESTING": True, "ADMIN_API_KEY": "test-key"},
            repository=self.repository,
        ).test_client()

        response = client.post(
            "/api/bikes",
            headers={"X-Admin-Token": "test-key"},
            json={
                "model": "Honda SP125",
                "brand": "Honda",
                "category": "Commuter",
                "engine_cc": 124,
                "mileage": None,
                "data_source_url": "https://www.honda2wheelersindia.com/motorcycle/sp-125",
                "verification_status": "verified",
                "source_verified_at": "2026-12-11",
                "specifications": {
                    "max_power": "8 kW @ 7500 rpm",
                    "max_torque": "10.9 Nm",
                    "fuel_tank_capacity_l": 11,
                    "top_speed_kmh": None,
                    "sweet_spot_speed_kmh": None,
                },
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.get_json()["mileage"])
        self.assertEqual(response.get_json()["verification_status"], "verified")

    def test_verified_catalogue_records_require_an_https_source(self):
        client = create_app(
            {"TESTING": True, "ADMIN_API_KEY": "test-key"},
            repository=self.repository,
        ).test_client()

        response = client.post(
            "/api/bikes",
            headers={"X-Admin-Token": "test-key"},
            json={
                "model": "Invalid source",
                "engine_cc": 300,
                "data_source_url": "http://example.invalid/specs",
                "verification_status": "verified",
            },
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("HTTPS", response.get_json()["message"])


if __name__ == "__main__":
    unittest.main()
