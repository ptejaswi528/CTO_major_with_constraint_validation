
from pymongo import MongoClient
from config import Config
import bcrypt
import certifi
from bson import ObjectId

client = MongoClient(
    Config.MONGODB_URI,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=15000
)

db = client["auth_db"]
users_collection = db.users


def create_user(email: str, password: str, name: str = ""):
    if users_collection.find_one({"email": email}):
        return None, "Email already registered"

    hashed = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    user = {
        "email": email,
        "password": hashed,
        "name": name
    }

    result = users_collection.insert_one(user)
    return str(result.inserted_id), None


def find_user_by_email(email: str):
    return users_collection.find_one({"email": email})


def verify_password(stored_hash, password: str) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"),
        stored_hash
    )


def find_user_by_id(user_id: str):
    try:
        return users_collection.find_one({"_id": ObjectId(user_id)})
    except Exception:
        return None
