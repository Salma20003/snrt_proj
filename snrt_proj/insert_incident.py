from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["snrt_db"]
collection = db["incidents"]

incidents = [
    {"ville": "Rabat", "etat": "en_cours", "equipement": "Caméra 1", "date": "2025-07-16"},
    {"ville": "Casablanca", "etat": "résolu", "equipement": "Serveur principal", "date": "2025-07-14"},
    {"ville": "Fès", "etat": "en_cours", "equipement": "Émetteur radio", "date": "2025-07-17"},
    {"ville": "Tanger", "etat": "en_cours", "equipement": "Antenne satellite", "date": "2025-07-15"},
]

collection.insert_many(incidents)

print("✅ Incidents ajoutés avec succès.")
