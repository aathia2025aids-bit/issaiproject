
import os
from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://127.0.0.1:27017"
)

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "smartgrama_db"
)

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client[DATABASE_NAME]


def check_connection():
    client.admin.command("ping")
    return True


def create_collections():
    collections = [
        "users",
        "products",
        "customers",
        "orders",
        "suppliers",
        "inventory",
        "production",
        "quality",
        "workers",
        "attendance",
        "payments"
    ]

    existing = db.list_collection_names()

    for name in collections:
        if name not in existing:
            db.create_collection(name)
            print(f"Created collection: {name}")

    return db.list_collection_names()


if __name__ == "__main__":
    check_connection()
    print("MongoDB connected successfully!")
    print("Database:", DATABASE_NAME)
    print("Collections:", create_collections())
