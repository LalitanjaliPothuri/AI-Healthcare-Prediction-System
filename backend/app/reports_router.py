from fastapi import APIRouter
from .auth import SessionLocal
from .models import Bed, Resource, Appointment
from datetime import datetime, timedelta

router = APIRouter()


@router.get('/bed_occupancy')
def bed_occupancy_report(days: int = 7):
    db = SessionLocal()
    total_beds = db.query(Bed).count()
    occupied = db.query(Bed).filter(Bed.is_occupied == True).count()
    return {"total_beds": total_beds, "occupied": occupied, "free": total_beds - occupied}


@router.get('/appointments_summary')
def appointments_summary(past_days: int = 7):
    db = SessionLocal()
    since = datetime.utcnow() - timedelta(days=past_days)
    total = db.query(Appointment).filter(Appointment.start_time >= since).count()
    by_status = {
        'pending': db.query(Appointment).filter(Appointment.start_time >= since, Appointment.status == 'pending').count(),
        'approved': db.query(Appointment).filter(Appointment.start_time >= since, Appointment.status == 'approved').count(),
        'cancelled': db.query(Appointment).filter(Appointment.start_time >= since, Appointment.status == 'cancelled').count(),
    }
    return {"total": total, "by_status": by_status}


@router.get('/resource_usage')
def resource_usage():
    db = SessionLocal()
    resources = db.query(Resource).all()
    return [{"name": r.name, "total": r.total_quantity, "available": r.available_quantity} for r in resources]
