from fastapi import APIRouter
from pydantic import BaseModel
from typing import Any, Dict

router = APIRouter()


class OutcomeIn(BaseModel):
    patient_id: int
    features: Dict[str, Any]


@router.post('/predict')
def predict_outcome(payload: OutcomeIn):
    # placeholder
    return {"recovery_probability": 0.85, "expected_stay_days": 5}
