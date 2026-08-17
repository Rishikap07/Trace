import time
from fastapi import APIRouter, HTTPException
from app.models.schemas import LogIngestRequest
from app.services.redis_queue import enqueue
router = APIRouter()
@router.post("/api/v1/ingest-log")
def ingest_log(payload: LogIngestRequest):
    try:
        data = payload.model_dump()
        data["timestamp"] = data["timestamp"].isoformat()
        enqueue(data)
        return {"message": "Log queued successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))