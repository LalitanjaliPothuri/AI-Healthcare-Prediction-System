from fastapi import APIRouter

router = APIRouter()


@router.get('/patient')
def patient_dashboard(patient_id: int = 0):
    return {"patient_id": patient_id, "appointments": [], "predictions": []}


@router.get('/doctor')
def doctor_dashboard(doctor_id: int = 0):
    return {"doctor_id": doctor_id, "today_patients": []}


@router.get('/admin')
def admin_dashboard():
    return {"beds": 42, "staff_on_duty": 12}
