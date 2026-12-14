from pymongo import MongoClient

MONGO_URL = "mongodb://localhost:27017/"

client = MongoClient(MONGO_URL)

database = client["edumanage_db"]

students_collection = database["students"]
users_collection = database["users"]

# Prevent duplicate user email addresses
users_collection.create_index("email", unique=True)

print("MongoDB connected successfully!")