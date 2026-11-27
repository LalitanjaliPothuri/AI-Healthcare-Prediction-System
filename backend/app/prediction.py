from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, Any
import os
import joblib
import numpy as np

router = APIRouter()


class PredictIn(BaseModel):
    age: int
    symptoms: Dict[str, Any]
    bp: float | None = None
    sugar: float | None = None
    cholesterol: float | None = None
    bmi: float | None = None


MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'ml_models', 'diabetes_model.joblib')


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


@router.post('/disease')
def predict_disease(payload: PredictIn):
    model = load_model()
    features = [
        payload.age or 0,
        payload.bp or 0.0,
        payload.sugar or 0.0,
        payload.cholesterol or 0.0,
        payload.bmi or 0.0,
    ]
    if model is None:
        return {"predicted_disease": "unknown", "risk_score": 0.5, "severity": "unknown", "note": "model not trained"}
    X = np.array(features).reshape(1, -1)
    pred = model.predict(X)[0]
    proba = float(model.predict_proba(X)[0][1]) if hasattr(model, 'predict_proba') else 0.0
    return {"predicted_class": int(pred), "risk_score": proba}
