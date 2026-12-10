
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from database import db
from models import UserRegister, UserLogin
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

users = db["users"]

users.create_index("email", unique=True)


@router.post("/register", status_code=201)
def register(data: UserRegister):

    email = str(data.email).lower().strip()

    if users.find_one({"email": email}):
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    new_user = {
        "name": data.name,
        "email": email,
        "phone": data.phone,
        "village": data.village,
        "user_type": data.user_type,
        "role": "user",
        "password": hash_password(data.password),
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = users.insert_one(new_user)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "message": "Registration successful",
        "user_id": str(result.inserted_id)
    }


@router.post("/login")
def login(data: UserLogin):

    email = str(data.email).lower().strip()

    user = users.find_one({"email": email})

    if not user or not verify_password(
        data.password, user["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(user["_id"])

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"],
            "village": user["village"],
            "user_type": user["user_type"]
        }
    }


@router.get("/me")
def profile(user_id: str = Depends(get_current_user)):

    if not ObjectId.is_valid(user_id):
        raise HTTPException(
            status_code=401,
            detail="Invalid user"
        )

    user = users.find_one(
        {"_id": ObjectId(user_id)},
        {"password": 0}
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user["_id"] = str(user["_id"])

    return user


from pydantic import BaseModel, Field

class ProfileUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    village: str = Field(min_length=1, max_length=150)

@router.put("/me")
def update_profile(data: ProfileUpdate, user_id: str = Depends(get_current_user)):
    if not ObjectId.is_valid(user_id):
        raise HTTPException(401, "Invalid user")
    if not data.name.strip() or not data.village.strip():
        raise HTTPException(400, "Name and village are required")
    result = users.update_one({"_id": ObjectId(user_id)}, {"$set": {"name": data.name.strip(), "village": data.village.strip()}})
    if not result.matched_count:
        raise HTTPException(404, "User not found")
    return profile(user_id)
