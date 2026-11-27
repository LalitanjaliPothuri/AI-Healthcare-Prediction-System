from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    role: str

    class Config:
        orm_mode = True


class PatientCreate(BaseModel):
    name: str
    age: Optional[int]
    gender: Optional[str]
    weight: Optional[float]
    height: Optional[float]
    blood_group: Optional[str]
    medical_conditions: Optional[str]
    allergies: Optional[str]
    insurance: Optional[str]


class PatientOut(PatientCreate):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class DoctorCreate(BaseModel):
    name: str
    department: Optional[str]
    specialization: Optional[str]
    experience_years: Optional[int]
    qualifications: Optional[str]
    available_slots: Optional[str]


class DoctorOut(DoctorCreate):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    start_time: datetime
    end_time: datetime
    notes: Optional[str]


class AppointmentOut(AppointmentCreate):
    id: int
    status: str

    class Config:
        orm_mode = True
