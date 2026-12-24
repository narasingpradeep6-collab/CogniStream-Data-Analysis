
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.app.analytics import (
    get_developer_summary,
    get_cognitive_load
)

# Initialize FastAPI
app = FastAPI(
    title="CogniStream API",
    description="Developer Flow-State and Cognitive Load Analytics",
    version="1.0.0"
)

# Enable communication between React and FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Home route
@app.get("/")
def home():
    return {
        "message": "Welcome to CogniStream API",
        "status": "running"
    }


# Health check route
@app.get("/health")
def health():
    return {"status": "healthy"}


# Developer activity analytics
@app.get("/developers")
def get_developers():
    try:
        return get_developer_summary()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# Cognitive load analytics
@app.get("/cognitive-load")
def cognitive_load():
    try:
        return get_cognitive_load()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
