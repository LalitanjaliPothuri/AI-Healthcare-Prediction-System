from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

router = APIRouter()


class TreatmentIn(BaseModel):
    disease: str
    severity: str


@router.post('/recommend')
def recommend_treatment(payload: TreatmentIn):
    # simple rule-based placeholder
    return {"treatment_plan": ["Lifestyle changes", "Medication A"], "recommended_specialist": "Cardiology"}
