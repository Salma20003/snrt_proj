from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["snrt_db"]

print("✅ Connexion réussie.")
print("Collections :", db.list_collection_names())
