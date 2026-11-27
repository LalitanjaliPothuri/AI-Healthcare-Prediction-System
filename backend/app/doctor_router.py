from fastapi import APIRouter, HTTPException
from typing import List
from .schemas import DoctorCreate, DoctorOut
from .models import Doctor
from .auth import SessionLocal

router = APIRouter()


@router.post("/", response_model=DoctorOut)
def create_doctor(payload: DoctorCreate):
    db = SessionLocal()
    d = Doctor(**payload.dict())
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


@router.get("/", response_model=List[DoctorOut])
def list_doctors():
    db = SessionLocal()
    docs = db.query(Doctor).all()
    return docs


@router.get("/{doctor_id}", response_model=DoctorOut)
def get_doctor(doctor_id: int):
    db = SessionLocal()
    d = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return d
