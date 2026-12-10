from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from bson import ObjectId

from database import db
from auth import get_current_user

router = APIRouter(
    prefix="/api/erp",
    tags=["ERP Management"]
)

MODULES = {
    "customers",
    "orders",
    "suppliers",
    "inventory",
    "production",
    "quality",
    "workers",
    "attendance",
    "payments"
}

PROTECTED = {
    "_id", "owner", "created_at", "updated_at"
}


def collection(module):
    if module not in MODULES:
        raise HTTPException(404, "Invalid ERP module")
    return db[module]


def clean_data(data):
    return {
        k: v for k, v in data.items()
        if k not in PROTECTED
        and not k.startswith("$")
        and "." not in k
    }


def serialize(record):
    record["_id"] = str(record["_id"])
    return record


@router.get("/dashboard")
def dashboard(user_id: str = Depends(get_current_user)):
    return {
        module: db[module].count_documents(
            {"owner": user_id}
        )
        for module in sorted(MODULES)
    }


@router.post("/{module}", status_code=201)
def create_record(
    module: str,
    data: dict,
    user_id: str = Depends(get_current_user)
):
    col = collection(module)
    record = clean_data(data)

    if not record:
        raise HTTPException(400, "Empty record")

    record["owner"] = user_id
    record["created_at"] = datetime.now(timezone.utc)

    result = col.insert_one(record)

    return {
        "message": "Record saved successfully",
        "id": str(result.inserted_id)
    }


@router.get("/{module}")
def get_records(
    module: str,
    user_id: str = Depends(get_current_user)
):
    col = collection(module)

    return [
        serialize(record)
        for record in col.find(
            {"owner": user_id}
        ).sort("created_at", -1)
    ]


@router.put("/{module}/{record_id}")
def update_record(
    module: str,
    record_id: str,
    data: dict,
    user_id: str = Depends(get_current_user)
):
    col = collection(module)

    if not ObjectId.is_valid(record_id):
        raise HTTPException(400, "Invalid record ID")

    record = clean_data(data)
    record["updated_at"] = datetime.now(timezone.utc)

    result = col.update_one(
        {
            "_id": ObjectId(record_id),
            "owner": user_id
        },
        {"$set": record}
    )

    if result.matched_count == 0:
        raise HTTPException(404, "Record not found")

    return {"message": "Record updated successfully"}


@router.delete("/{module}/{record_id}")
def delete_record(
    module: str,
    record_id: str,
    user_id: str = Depends(get_current_user)
):
    col = collection(module)

    if not ObjectId.is_valid(record_id):
        raise HTTPException(400, "Invalid record ID")

    result = col.delete_one({
        "_id": ObjectId(record_id),
        "owner": user_id
    })

    if result.deleted_count == 0:
        raise HTTPException(404, "Record not found")

    return {"message": "Record deleted successfully"}