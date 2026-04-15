"""
PyMongo database connection and query helpers.
"""
import pymongo
from django.conf import settings

_client = None
_db = None


def get_db():
    global _client, _db
    if _db is None:
        _client = pymongo.MongoClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)
        _db = _client[settings.MONGO_DB_NAME]
    return _db


def get_collection():
    db = get_db()
    return db[settings.MONGO_COLLECTION]


def get_all_records(filters=None):
    col = get_collection()
    query = filters or {}
    return list(col.find(query, {"_id": 0}))


def get_distinct(field):
    col = get_collection()
    return sorted(col.distinct(field))


def get_years():
    return get_distinct("year")


def get_states():
    return get_distinct("state")


def get_education_levels():
    return get_distinct("education_level")


def aggregate(pipeline):
    col = get_collection()
    return list(col.aggregate(pipeline))


def count_records():
    col = get_collection()
    return col.count_documents({})
