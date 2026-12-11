import unittest
from unittest.mock import patch

import certifi
from bson import ObjectId
from pymongo.errors import ServerSelectionTimeoutError

from backend.database import DatabaseNotConfiguredError, MongoRepository


class MongoRepositoryTests(unittest.TestCase):
    @patch("backend.database.MongoClient")
    def test_ping_selects_database_and_creates_collections_indexes(self, client_class):
        client = client_class.return_value
        database = client.__getitem__.return_value
        repository = MongoRepository("mongodb+srv://private-uri", "planner")

        self.assertTrue(repository.ping())

        client_class.assert_called_once_with(
            "mongodb+srv://private-uri",
            tls=True,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
        )
        client.__getitem__.assert_called_once_with("planner")
        self.assertEqual(database.command.call_count, 2)
        database.command.assert_any_call("ping")
        database.motorcycles.create_index.assert_any_call("model")
        database.trips.create_index.assert_called_once_with([("created_at", -1)])
        self.assertEqual(database.validations.create_index.call_count, 2)

    @patch("backend.database.MongoClient")
    def test_failed_ping_does_not_mark_repository_connected(self, client_class):
        client = client_class.return_value
        database = client.__getitem__.return_value
        database.command.side_effect = ServerSelectionTimeoutError("unavailable")
        repository = MongoRepository("mongodb+srv://private-uri", "planner")

        with self.assertRaises(ServerSelectionTimeoutError):
            repository.ping()

        self.assertFalse(repository._connected)
        client.close.assert_called_once()

    def test_missing_uri_fails_explicitly(self):
        repository = MongoRepository("", "planner")

        with self.assertRaisesRegex(DatabaseNotConfiguredError, "MONGODB_URI"):
            repository.ping()

    @patch("backend.database.MongoClient")
    def test_motorcycle_insert_and_retrieval_use_selected_collection(self, client_class):
        client = client_class.return_value
        database = client.__getitem__.return_value
        bike_collection = database.motorcycles
        motorcycle_id = ObjectId()
        bike_collection.insert_one.return_value.inserted_id = motorcycle_id
        bike_collection.find_one.return_value = {
            "_id": motorcycle_id,
            "model": "Test Motorcycle",
            "engine_cc": 350,
            "mileage": 30,
        }
        repository = MongoRepository("mongodb+srv://private-uri", "planner")

        result = repository.insert_motorcycle(
            {"model": "Test Motorcycle", "engine_cc": 350, "mileage": 30}
        )

        self.assertEqual(result["model"], "Test Motorcycle")
        bike_collection.insert_one.assert_called_once_with(
            {
                "model": "Test Motorcycle",
                "engine_cc": 350,
                "mileage": 30,
                "model_key": "test motorcycle",
            }
        )
        bike_collection.find_one.assert_called_once_with({"_id": motorcycle_id})

    @patch("backend.database.MongoClient")
    def test_motorcycle_name_search_uses_normalized_unique_index(self, client_class):
        database = client_class.return_value.__getitem__.return_value
        database.command.return_value = {"ok": 1}
        database.motorcycles.find_one.return_value = {
            "model": "Honda SP125",
            "model_key": "honda sp125",
        }
        repository = MongoRepository("mongodb+srv://private-uri", "planner")

        result = repository.find_motorcycle(" HONDA SP125 ")

        self.assertEqual(result["model"], "Honda SP125")
        database.motorcycles.find_one.assert_called_with(
            {"model_key": "honda sp125"}
        )


if __name__ == "__main__":
    unittest.main()
