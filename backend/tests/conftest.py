
import os
import sys
from pathlib import Path

# Add backend directory to Python import path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Use a separate test database
os.environ["DATABASE_NAME"] = "edumanage_test_db"
os.environ.setdefault(
    "MONGO_URL",
    "mongodb://localhost:27017/"
)

from fastapi.testclient import TestClient
from main import app
from database import (
    students_collection,
    users_collection,
    sessions_collection
)


import pytest


@pytest.fixture
def client():

    students_collection.delete_many({})
    users_collection.delete_many({})
    sessions_collection.delete_many({})

    with TestClient(app) as test_client:
        yield test_client

    students_collection.delete_many({})
    users_collection.delete_many({})
    sessions_collection.delete_many({})
