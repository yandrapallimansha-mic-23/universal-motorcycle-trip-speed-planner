import logging
import re
import threading

import certifi
from bson import ObjectId
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError


logger = logging.getLogger(__name__)


class DatabaseNotConfiguredError(RuntimeError):
    """Raised when a database operation is requested without a MongoDB URI."""


class MongoRepository:
    def __init__(self, uri, database_name, server_selection_timeout_ms=5000):
        self._uri = uri
        self._database_name = database_name
        self._timeout_ms = server_selection_timeout_ms
        self._client = None
        self._database = None
        self._connected = False
        self._indexes_ready = False
        self._lock = threading.Lock()

    @property
    def database(self):
        self.connect()
        return self._database

    def connect(self):
        if not self._uri:
            raise DatabaseNotConfiguredError(
                "MongoDB is not configured. Set MONGODB_URI in backend/.env."
            )

        with self._lock:
            if self._connected:
                return self._database
            if self._client is None:
                self._client = MongoClient(
                    self._uri,
                    tls=True,
                    tlsCAFile=certifi.where(),
                    serverSelectionTimeoutMS=self._timeout_ms,
                    connectTimeoutMS=self._timeout_ms,
                )
                self._database = self._client[self._database_name]
            try:
                self._database.command("ping")
                self._create_indexes()
            except PyMongoError:
                self._client.close()
                self._client = None
                self._database = None
                raise
            self._connected = True
        return self._database

    def _create_indexes(self):
        if self._indexes_ready:
            return
        db = self._database
        db.motorcycles.create_index("model")
        db.motorcycles.create_index("model_key", unique=True, sparse=True)
        db.motorcycles.create_index("engine_cc")
        db.trips.create_index([("created_at", -1)])
        db.validations.create_index([("trip_id", 1), ("created_at", -1)])
        db.validations.create_index([("created_at", -1)])
        self._indexes_ready = True

    def ping(self):
        database = self.connect()
        database.command("ping")
        return True

    def list_motorcycles(self):
        return list(self.database.motorcycles.find().sort("model", 1))

    def get_motorcycle(self, motorcycle_id):
        if not ObjectId.is_valid(motorcycle_id):
            return None
        return self.database.motorcycles.find_one({"_id": ObjectId(motorcycle_id)})

    def find_motorcycle(self, model_or_cc):
        model_key = model_or_cc.strip().casefold()
        by_model = self.database.motorcycles.find_one({"model_key": model_key})
        if by_model is None:
            escaped = re.escape(model_or_cc)
            by_model = self.database.motorcycles.find_one(
                {"model": {"$regex": f"^{escaped}$", "$options": "i"}}
            )
        if by_model:
            return by_model
        try:
            engine_cc = float(model_or_cc)
        except ValueError:
            return None
        matches = list(
            self.database.motorcycles.find(
                {
                    "$or": [
                        {"engine_cc": engine_cc},
                        {"engine_cc": int(engine_cc)}
                        if engine_cc.is_integer()
                        else {"engine_cc": engine_cc},
                    ]
                }
            ).limit(2)
        )
        if len(matches) > 1:
            raise ValueError(
                "More than one motorcycle matches that engine capacity; use its model."
            )
        return matches[0] if matches else None

    def insert_motorcycle(self, motorcycle):
        document = {
            **motorcycle,
            "model_key": motorcycle["model"].casefold(),
        }
        result = self.database.motorcycles.insert_one(document)
        return self.get_motorcycle(str(result.inserted_id))

    def update_motorcycle(self, motorcycle_id, updates):
        if not ObjectId.is_valid(motorcycle_id):
            return None
        updates = dict(updates)
        if "model" in updates:
            updates["model_key"] = updates["model"].casefold()
        return self.database.motorcycles.find_one_and_update(
            {"_id": ObjectId(motorcycle_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    def insert_trip(self, trip):
        result = self.database.trips.insert_one(trip)
        return str(result.inserted_id)

    def get_trip(self, trip_id):
        if not ObjectId.is_valid(trip_id):
            return None
        return self.database.trips.find_one({"_id": ObjectId(trip_id)})

    def list_trips(self, limit=50):
        return list(
            self.database.trips.find().sort("created_at", -1).limit(limit)
        )

    def update_trip(self, trip_id, updates):
        if not ObjectId.is_valid(trip_id):
            return None
        return self.database.trips.find_one_and_update(
            {"_id": ObjectId(trip_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    def insert_validation(self, validation):
        result = self.database.validations.insert_one(validation)
        return str(result.inserted_id)

    def list_validations(self, trip_id=None, limit=500):
        query = {"trip_id": trip_id} if trip_id else {}
        return list(
            self.database.validations.find(query)
            .sort("created_at", -1)
            .limit(limit)
        )

    def update_validation(self, validation_id, updates):
        if not ObjectId.is_valid(validation_id):
            return None
        return self.database.validations.find_one_and_update(
            {"_id": ObjectId(validation_id)},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    def close(self):
        if self._client is not None:
            self._client.close()
            self._client = None
            self._database = None
            self._connected = False
            self._indexes_ready = False
            logger.info("MongoDB client closed.")
