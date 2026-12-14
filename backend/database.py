
import os

from pymongo import MongoClient

MONGO_URL = os.getenv(
    "MONGO_URL",
    "mongodb://localhost:27017/"
)

client = MongoClient(MONGO_URL)

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "edumanage_db"
)

database = client[DATABASE_NAME]

students_collection = database["students"]
users_collection = database["users"]
sessions_collection = database["sessions"]

# Prevent duplicate user email addresses
users_collection.create_index("email", unique=True)

# Prevent duplicate session token hashes
sessions_collection.create_index("token_hash", unique=True)

# Automatically delete expired sessions
sessions_collection.create_index(
    "expires_at",
    expireAfterSeconds=0
)

print("MongoDB connected successfully!")
