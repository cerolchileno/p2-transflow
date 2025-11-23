import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")
MONGO_DB = os.getenv("MONGO_DB", "transflow_db")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "corridas")

_client = AsyncIOMotorClient(MONGO_URI)
_db = _client[MONGO_DB]
_collection = _db[MONGO_COLLECTION]

def get_collection():
    return _collection
