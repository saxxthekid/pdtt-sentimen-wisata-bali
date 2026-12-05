import os
from pymongo import MongoClient
client = MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017'), serverSelectionTimeoutMS=4000)
db = client['wisata_bali']
reviews, predictions = db['reviews'], db['predictions']
