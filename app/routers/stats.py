from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/api", tags=["stats"])


@router.get("/stats/{key}", response_model=schemas.StatsResponse)
def get_stats(key: str, db: Session = Depends(get_db)):
    url = crud.get_by_key(db, key)
    if not url:
        raise HTTPException(status_code=404, detail="short URL not found")
    return crud.get_stats(db, url)
