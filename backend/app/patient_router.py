from fastapi import APIRouter, HTTPException, Depends
from typing import List
from .schemas import PatientCreate, PatientOut
from .models import Patient
from .auth import SessionLocal

router = APIRouter()


@router.post("/", response_model=PatientOut)
def create_patient(payload: PatientCreate):
    db = SessionLocal()
    p = Patient(**payload.dict())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@router.get("/", response_model=List[PatientOut])
def list_patients():
    db = SessionLocal()
    patients = db.query(Patient).all()
    return patients


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: int):
    db = SessionLocal()
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Patient not found")
    return p
