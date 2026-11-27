from fastapi import APIRouter, HTTPException
from typing import List
from .auth import SessionLocal
from .models import Bed, Resource

router = APIRouter()


@router.get('/beds', response_model=List[dict])
def list_beds():
    db = SessionLocal()
    beds = db.query(Bed).all()
    return [{"id": b.id, "ward": b.ward, "bed_number": b.bed_number, "is_icu": b.is_icu, "is_occupied": b.is_occupied} for b in beds]


@router.post('/beds/allocate')
def allocate_bed(prefer_icu: bool = False):
    db = SessionLocal()
    q = db.query(Bed).filter(Bed.is_occupied == False)
    if prefer_icu:
        q = q.filter(Bed.is_icu == True)
    b = q.first()
    if not b:
        raise HTTPException(status_code=404, detail='No available bed')
    b.is_occupied = True
    db.add(b)
    db.commit()
    return {"allocated_bed": b.id, "bed_number": b.bed_number}


@router.get('/resources', response_model=List[dict])
def list_resources():
    db = SessionLocal()
    items = db.query(Resource).all()
    return [{"id": r.id, "name": r.name, "total": r.total_quantity, "available": r.available_quantity} for r in items]


@router.post('/resources/adjust')
def adjust_resource(resource_id: int, delta: int):
    db = SessionLocal()
    r = db.query(Resource).filter(Resource.id == resource_id).first()
    if not r:
        raise HTTPException(status_code=404, detail='Resource not found')
    r.available_quantity = max(0, r.available_quantity + delta)
    db.add(r)
    db.commit()
    return {"id": r.id, "available": r.available_quantity}
