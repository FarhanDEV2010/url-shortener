from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import crud, models, schemas
from ..config import settings
from ..database import get_db

router = APIRouter(tags=["urls"])


@router.post("/api/urls", response_model=schemas.URLInfo, status_code=201)
def create_short_url(data: schemas.URLCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_url(db, data)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="key conflict, please retry")


@router.get("/api/urls", response_model=list[schemas.URLInfo])
def list_short_urls(offset: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    return crud.list_urls(db, offset=offset, limit=limit)


@router.get("/api/urls/{key}", response_model=schemas.URLInfo)
def get_url_info(key: str, db: Session = Depends(get_db)):
    url = crud.get_by_key(db, key)
    if not url or not url.is_active:
        raise HTTPException(status_code=404, detail="short URL not found")
    return url


@router.delete("/api/urls/{key}", status_code=204)
def deactivate_url(key: str, db: Session = Depends(get_db)):
    url = crud.get_by_key(db, key)
    if not url:
        raise HTTPException(status_code=404, detail="short URL not found")
    crud.deactivate(db, url)


@router.get("/{key}", include_in_schema=False)
def redirect(key: str, request: Request, db: Session = Depends(get_db)):
    url = crud.get_by_key(db, key)
    if not url or not url.is_active:
        raise HTTPException(status_code=404, detail="short URL not found")
    crud.record_click(db, url, dict(request.headers))
    target = str(url.target_url)
    if not target.startswith(("http://", "https://")):
        target = "https://" + target
    return RedirectResponse(target, status_code=307)
