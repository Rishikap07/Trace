from fastapi import APIRouter, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.storage.database import SessionLocal, BuildMetadata
from app.models.schemas import BuildResponse
router = APIRouter()
@router.get("/api/v1/builds", response_model=List[BuildResponse])
def get_builds(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
):
    db: Session = SessionLocal()
    builds = (
        db.query(BuildMetadata)
        .order_by(BuildMetadata.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    db.close()
    return builds
@router.get("/api/v1/builds/{build_id}", response_model=BuildResponse)
def get_build(build_id: str):
    db: Session = SessionLocal()
    build = db.query(BuildMetadata).filter_by(build_id=build_id).first()
    db.close()
    if not build:
        raise HTTPException(status_code=404, detail="Build not found")
    return build