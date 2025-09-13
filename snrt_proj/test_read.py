# test_read.py
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["snrt_db"]
collection = db["incidents"]

incidents = list(collection.find())
print(f"Nombre d'incidents : {len(incidents)}")
for incident in incidents:
    print(incident)
