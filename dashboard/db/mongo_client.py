import pymongo
import pandas as pd
import os
from django.conf import settings
from dashboard.data.mock_data_generator import generate_mock_data

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "waste_analysis_db"
COLLECTION_NAME = "waste_records"

fallback_to_csv = False
_db = None
_client = None

def get_db():
    global fallback_to_csv, _db, _client
    if fallback_to_csv:
        return None
        
    if _db is not None:
        return _db
        
    try:
        # 2 second timeout to quickly fallback if MongoDB is not running
        _client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
        _client.admin.command('ismaster')
        _db = _client[DB_NAME]
        return _db
    except pymongo.errors.ServerSelectionTimeoutError:
        print("Warning: MongoDB not available. Falling back to CSV data.")
        fallback_to_csv = True
        return None

def seed_data_if_empty():
    db = get_db()
    if db is None:
        # Ensure CSV exists
        csv_path = os.path.join(os.path.dirname(__file__), '../data/solid_waste_data.csv')
        if not os.path.exists(csv_path):
            generate_mock_data(1000)
        return

    col = db[COLLECTION_NAME]
    if col.count_documents({}) == 0:
        print("Seeding MongoDB with mock data...")
        df = generate_mock_data(1000)
        records = df.to_dict('records')
        col.insert_many(records)
        print("Seeding complete.")

def get_waste_data():
    db = get_db()
    if db is not None:
        col = db[COLLECTION_NAME]
        data = list(col.find({}, {"_id": 0}))
        if not data:
            seed_data_if_empty()
            data = list(col.find({}, {"_id": 0}))
        return pd.DataFrame(data)
    else:
        # Fallback to CSV
        csv_path = os.path.join(os.path.dirname(__file__), '../data/solid_waste_data.csv')
        if not os.path.exists(csv_path):
            seed_data_if_empty()
        return pd.read_csv(csv_path)

if __name__ == "__main__":
    df = get_waste_data()
    print(f"Loaded {len(df)} records for analysis.")
