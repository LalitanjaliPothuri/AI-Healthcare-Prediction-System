import requests, time

def wait(url, timeout=15):
    for _ in range(timeout):
        try:
            r = requests.get(url, timeout=2)
            if r.status_code < 500:
                return True
        except Exception:
            time.sleep(1)
    return False

if not wait("http://127.0.0.1:8000/docs", timeout=20):
    print("FastAPI docs not reachable after timeout")
    raise SystemExit(2)

d_payload = {"age": 45, "systolic": 120, "sugar": 90, "cholesterol": 180, "bmi": 25.0, "symptom_load": 3}
o_payload = {"age": 45, "severity": 2, "oxygen": 95, "comorbidities": 1}

r1 = requests.post("http://127.0.0.1:8000/predict/disease", json=d_payload, timeout=10)
print("/predict/disease ->", r1.status_code, r1.text)

r2 = requests.post("http://127.0.0.1:8000/predict/outcome", json=o_payload, timeout=10)
print("/predict/outcome ->", r2.status_code, r2.text)

# Quick Streamlit check
try:
    r3 = requests.get("http://127.0.0.1:8501", timeout=5)
    print("Streamlit ->", r3.status_code)
except Exception as e:
    print("Streamlit not reachable:", e)
