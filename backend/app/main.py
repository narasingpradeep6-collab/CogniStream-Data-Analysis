
from fastapi import FastAPI, HTTPException

from backend.app.analytics import (
    get_developer_summary,
    get_cognitive_load
)

app = FastAPI(
    title="CogniStream API",
    description="Developer Flow-State and Cognitive Load Analytics",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CogniStream API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/developers")
def get_developers():
    try:
        return get_developer_summary()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.get("/cognitive-load")
def cognitive_load():
    try:
        return get_cognitive_load()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

