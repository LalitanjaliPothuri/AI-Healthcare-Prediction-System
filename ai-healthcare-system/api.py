from typing import Dict
from fastapi import FastAPI
from pydantic import BaseModel

from healthcare_ai import ml

app = FastAPI(title="Healthcare AI API")


class DiseaseInput(BaseModel):
    age: int
    systolic: int
    sugar: int
    cholesterol: int
    bmi: float
    symptom_load: int


class OutcomeInput(BaseModel):
    age: int
    severity: int
    oxygen: int
    comorbidities: int


@app.post("/predict/disease")
def predict_disease(payload: DiseaseInput) -> Dict:
    result = ml.predict_disease(payload.age, payload.systolic, payload.sugar, payload.cholesterol, payload.bmi, payload.symptom_load)
    return {
        "disease": result.disease,
        "risk_score": result.risk_score,
        "severity": result.severity,
        "model": result.model_name,
        "accuracy": result.model_accuracy,
    }


@app.post("/predict/outcome")
def predict_outcome(payload: OutcomeInput) -> Dict:
    result = ml.predict_outcome(payload.age, payload.severity, payload.oxygen, payload.comorbidities)
    return {
        "recovery_probability": result.recovery_probability,
        "icu_requirement": result.icu_requirement,
        "readmission_risk": result.readmission_risk,
        "mortality_risk": result.mortality_risk,
        "stay_days": result.stay_days,
        "model": result.model_name,
        "accuracy": result.model_accuracy,
    }
