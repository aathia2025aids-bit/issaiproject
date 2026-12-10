from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sklearn.linear_model import LinearRegression
from typing import List
import numpy as np
import math

from database import db
from auth import get_current_user

router = APIRouter(
    prefix="/api/ai",
    tags=["AI Analytics"]
)


class ForecastInput(BaseModel):
    sales: List[float] = Field(min_length=3, max_length=120)
    material: float = Field(ge=0)
    stock: float = Field(ge=0)
    capacity: float = Field(gt=0)
    days: int = Field(gt=0)


@router.post("/forecast")
def forecast(
    data: ForecastInput,
    user_id: str = Depends(get_current_user)
):
    from fastapi import HTTPException

    if any(not math.isfinite(x) or x < 0 for x in data.sales):
        raise HTTPException(400, "Invalid sales values")

    if not all(math.isfinite(x) for x in [
        data.material, data.stock, data.capacity
    ]):
        raise HTTPException(400, "Invalid numeric input")

    X = np.arange(len(data.sales)).reshape(-1, 1)
    y = np.array(data.sales)

    model = LinearRegression()
    model.fit(X, y)

    prediction = model.predict([[len(data.sales)]])[0]
    demand = max(0, round(float(prediction)))

    materials = max(
        0, demand * data.material - data.stock
    )

    workers = math.ceil(
        demand / (data.capacity * data.days)
    )

    return {
        "model": "Linear Regression",
        "predicted_demand": demand,
        "required_material": round(materials, 2),
        "required_workers": workers,
        "trend": (
            "Increasing" if model.coef_[0] > 0
            else "Decreasing" if model.coef_[0] < 0
            else "Stable"
        )
    }


@router.get("/insights")
def insights(user_id: str = Depends(get_current_user)):

    query = {"owner": user_id}

    inventory = list(db.inventory.find(query))
    orders = list(db.orders.find(query))
    payments = list(db.payments.find(query))

    def number(value):
        try:
            n = float(value or 0)
            return n if math.isfinite(n) else 0
        except (ValueError, TypeError):
            return 0

    low_stock = [
        {
            "material": r.get("material", ""),
            "unit": r.get("unit", ""),
            "shortage": round(number(r.get("minimum", r.get("min_stock"))) - number(r.get("qty")), 6),
            "available": number(r.get("qty")),
            "minimum": number(
                r.get("minimum", r.get("min_stock"))
            )
        }
        for r in inventory
        if number(r.get("qty")) < number(
            r.get("minimum", r.get("min_stock"))
        )
    ]

    revenue = sum(
        number(r.get("qty")) * number(r.get("price"))
        for r in orders
        if r.get("status") == "Completed"
    )

    pending_payments = sum(
        number(r.get("qty")) * number(r.get("price"))
        + number(r.get("extra"))
        for r in payments
        if r.get("status") == "Pending"
    )

    return {
        "total_orders": len(orders),
        "pending_orders": sum(
            r.get("status") != "Completed"
            for r in orders
        ),
        "low_stock": low_stock,
        "completed_order_value": revenue,
        "pending_payments": pending_payments
    }