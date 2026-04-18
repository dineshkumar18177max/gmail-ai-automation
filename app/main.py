import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine
from app.models.base import Base
from app.api.router import router as api_router

# Initialize Database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Gmail Integration System",
    description="A FastAPI app that automates reading and classifying Gmail via OpenAI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Gmail AI Integration Service running."}
