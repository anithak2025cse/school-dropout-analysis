"""
MongoDB Import Script
Reads school_dropout_data.csv and imports records into MongoDB
Collection: dropout_db.records
"""

import pandas as pd
import pymongo
import os
import sys

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "dropout_db"
COLLECTION_NAME = "records"

def import_data():
    csv_path = os.path.join(os.path.dirname(__file__), "school_dropout_data.csv")

    if not os.path.exists(csv_path):
        print("[ERROR] Dataset CSV not found. Run generate_dataset.py first.")
        sys.exit(1)

    print(f"[READ] Reading CSV: {csv_path}")
    df = pd.read_csv(csv_path)
    print(f"   -> {len(df)} records loaded")

    try:
        client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.server_info()
        print("[OK] Connected to MongoDB")
    except pymongo.errors.ServerSelectionTimeoutError:
        print("[ERROR] Cannot connect to MongoDB. Make sure MongoDB is running on localhost:27017")
        sys.exit(1)

    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # Drop existing data and re-import
    collection.drop()
    print(f"[DEL] Cleared existing '{COLLECTION_NAME}' collection")

    records = df.to_dict(orient="records")
    result = collection.insert_many(records)
    print(f"[OK] Inserted {len(result.inserted_ids)} records into '{DB_NAME}.{COLLECTION_NAME}'")

    # Create indexes for fast queries
    collection.create_index([("state", 1)])
    collection.create_index([("year", 1)])
    collection.create_index([("education_level", 1)])
    collection.create_index([("dropout_rate_total", -1)])
    print("[OK] Indexes created on: state, year, education_level, dropout_rate_total")

    client.close()
    print("\n[DONE] Import complete! Database ready.")

if __name__ == "__main__":
    import_data()
