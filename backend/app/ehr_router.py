from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
from .auth import SessionLocal
from .models import Report, Patient
import os

router = APIRouter()

REPORTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'reports')
os.makedirs(REPORTS_DIR, exist_ok=True)


@router.post('/upload')
async def upload_report(patient_id: int, file: UploadFile = File(...)):
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail='Empty file')
    db = SessionLocal()
    p = db.query(Patient).filter(Patient.id == patient_id).first()
    if not p:
        raise HTTPException(status_code=404, detail='Patient not found')
    filename = f"{patient_id}_{int(__import__('time').time())}_{file.filename}"
    path = os.path.join(REPORTS_DIR, filename)
    with open(path, 'wb') as f:
        f.write(contents)
    report = Report(patient_id=patient_id, filename=filename, content_type=file.content_type)
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"status": "uploaded", "report_id": report.id, "filename": filename}


@router.get('/{patient_id}/reports')
def list_reports(patient_id: int):
    db = SessionLocal()
    reports = db.query(Report).filter(Report.patient_id == patient_id).all()
    return [{"id": r.id, "filename": r.filename, "uploaded_at": r.uploaded_at.isoformat()} for r in reports]
