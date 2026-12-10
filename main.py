from ai_analytics import router as analytics_router
from ai_assistant import router as assistant_router
from erp import router as erp_router
from products import router as products_router
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError

from database import check_connection, DATABASE_NAME
from users import router as users_router

app = FastAPI(
    title="SmartGrama AI Backend",
    description="Rural Manufacturing ERP System",
    version="1.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8000",
        "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(users_router)
app.include_router(products_router)
app.include_router(erp_router)
app.include_router(analytics_router)
app.include_router(assistant_router)

@app.get("/api/health")
def health_check():
    try:
        check_connection()

        return {
            "backend": "online",
            "database": "connected",
            "database_name": DATABASE_NAME,
            "version": "1.2.0",
            "status": "success"
        }

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="MongoDB connection failed"
        )


app.mount("/", StaticFiles(directory=Path(__file__).parent / "frontend", html=True), name="frontend")
