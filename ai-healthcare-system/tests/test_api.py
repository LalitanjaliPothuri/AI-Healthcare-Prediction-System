from fastapi.testclient import TestClient

from api import app


client = TestClient(app)


def test_predict_disease_endpoint():
    payload = {
        "age": 50,
        "systolic": 130,
        "sugar": 150,
        "cholesterol": 200,
        "bmi": 28.0,
        "symptom_load": 4,
    }
    res = client.post("/predict/disease", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "disease" in data and "risk_score" in data


def test_predict_outcome_endpoint():
    payload = {"age": 60, "severity": 6, "oxygen": 90, "comorbidities": 1}
    res = client.post("/predict/outcome", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "recovery_probability" in data and "stay_days" in data
