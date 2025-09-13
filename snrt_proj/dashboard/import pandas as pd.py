import pandas as pd
from pymongo import MongoClient

# Lecture du CSV
df = pd.read_csv("C:/Users/DELL/Downloads/salmaelmoo2/Ouazzane.IRD_alarm.csv")

# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["dem_fm"]
collection = db["equipements"]

# Insertion
collection.insert_many(df.to_dict(orient="records"))
print("✅ Données importées avec succès dans MongoDB")
