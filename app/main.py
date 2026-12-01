from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

PROJECT_NAME = "403"
SERVICE_NAME = "403-cloud-api"

app = FastAPI(
    title="403 Cloud API",
    version="0.1.0",
    description="Week 1 connectivity skeleton for project 403.",
)

# Development only. Restrict origins before production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class TestRequest(BaseModel):
    # Strip surrounding whitespace so "   " is rejected by min_length.
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(default="Hello from 403", min_length=1, max_length=200)
    client_id: str | None = Field(default=None, max_length=100)


@app.get("/")
def root():
    return {
        "project": PROJECT_NAME,
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "timestamp_utc": utc_now_iso(),
    }


@app.post("/api/v1/test")
def test_endpoint(payload: TestRequest):
    return {
        "success": True,
        "project": PROJECT_NAME,
        "received_message": payload.message,
        "message": f"Server received: {payload.message}",
        "received_client_id": payload.client_id,
        "request_id": str(uuid4()),
        "server_time_utc": utc_now_iso(),
    }
