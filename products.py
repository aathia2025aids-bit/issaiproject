from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime, timezone
from bson import ObjectId

from database import db
from auth import get_current_user

router = APIRouter(
    prefix="/api/products",
    tags=["Marketplace"]
)

products = db["products"]


class ProductData(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    category: str
    price: float = Field(gt=0, allow_inf_nan=False)
    qty: float = Field(gt=0, allow_inf_nan=False)
    village: str
    description: str = ""
    contact: str
    photo: str = Field(default="", max_length=2100000)
    status: Literal["Available", "Sold"] = "Available"


def serialize(product):
    product["_id"] = str(product["_id"])
    return product


@router.post("", status_code=201)
def create_product(
    data: ProductData,
    user_id: str = Depends(get_current_user)
):
    product = data.model_dump()
    product["owner"] = user_id
    product["created_at"] = datetime.now(timezone.utc)

    result = products.insert_one(product)

    return {
        "message": "Product added successfully",
        "product_id": str(result.inserted_id)
    }


@router.get("")
def get_products(
    user_id: str = Depends(get_current_user)
):
    return [
        serialize(p)
        for p in products.find(
            {"status": "Available"}
        ).sort("created_at", -1)
    ]


@router.get("/mine")
def my_products(
    user_id: str = Depends(get_current_user)
):
    return [
        serialize(p)
        for p in products.find(
            {"owner": user_id}
        ).sort("created_at", -1)
    ]


@router.put("/{product_id}")
def update_product(
    product_id: str,
    data: ProductData,
    user_id: str = Depends(get_current_user)
):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(400, "Invalid product ID")

    result = products.update_one(
        {
            "_id": ObjectId(product_id),
            "owner": user_id
        },
        {"$set": data.model_dump()}
    )

    if result.matched_count == 0:
        raise HTTPException(404, "Product not found")

    return {"message": "Product updated successfully"}


@router.delete("/{product_id}")
def delete_product(
    product_id: str,
    user_id: str = Depends(get_current_user)
):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(400, "Invalid product ID")

    result = products.delete_one({
        "_id": ObjectId(product_id),
        "owner": user_id
    })

    if result.deleted_count == 0:
        raise HTTPException(404, "Product not found")

    return {"message": "Product deleted successfully"}