import time
import requests


def wait_for(url, timeout=20):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = requests.get(url, timeout=2)
            return True
        except Exception:
            time.sleep(0.5)
    return False


def call_disease():
    payload = {
        "age": 55,
        "systolic": 140,
        "sugar": 160,
        "cholesterol": 210,
        "bmi": 30.0,
        "symptom_load": 6,
    }
    r = requests.post("http://127.0.0.1:8000/predict/disease", json=payload, timeout=10)
    print("/predict/disease response:")
    print(r.status_code)
    print(r.json())


def call_outcome():
    payload = {"age": 65, "severity": 7, "oxygen": 88, "comorbidities": 2}
    r = requests.post("http://127.0.0.1:8000/predict/outcome", json=payload, timeout=10)
    print("/predict/outcome response:")
    print(r.status_code)
    print(r.json())


if __name__ == "__main__":
    ok = wait_for("http://127.0.0.1:8000/docs", timeout=25)
    if not ok:
        print("API did not become ready in time")
        raise SystemExit(2)
    call_disease()
    call_outcome()
    print("Done")
