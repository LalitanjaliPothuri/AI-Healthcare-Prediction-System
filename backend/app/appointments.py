from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
from .schemas import AppointmentCreate, AppointmentOut
from .models import Appointment, Doctor
from .auth import SessionLocal

router = APIRouter()


def overlaps(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a


@router.post("/", response_model=AppointmentOut)
def create_appointment(payload: AppointmentCreate):
    db = SessionLocal()
    # simple existence checks
    doc = db.query(Doctor).filter(Doctor.id == payload.doctor_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail='Doctor not found')
    # check overlapping appointments for doctor
    existing = db.query(Appointment).filter(Appointment.doctor_id == payload.doctor_id).all()
    for e in existing:
        if overlaps(e.start_time, e.end_time, payload.start_time, payload.end_time):
            raise HTTPException(status_code=409, detail='Requested slot overlaps existing appointment')
    appt = Appointment(**payload.dict())
    db.add(appt)
    db.commit()
    db.refresh(appt)
    return appt


@router.get("/doctor/{doctor_id}", response_model=List[AppointmentOut])
def list_doctor_appointments(doctor_id: int):
    db = SessionLocal()
    appts = db.query(Appointment).filter(Appointment.doctor_id == doctor_id).all()
    return appts


@router.get("/patient/{patient_id}", response_model=List[AppointmentOut])
def list_patient_appointments(patient_id: int):
    db = SessionLocal()
    appts = db.query(Appointment).filter(Appointment.patient_id == patient_id).all()
    return appts
