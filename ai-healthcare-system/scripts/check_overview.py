import requests

urls = ["http://127.0.0.1:8501/", "http://127.0.0.1:8501/" ]
for url in urls:
    try:
        r = requests.get(url, timeout=5)
        text = r.text
        found = {
            'Bed Occupancy': 'Bed Occupancy' in text,
            'Resource Usage': 'Resource Usage' in text or 'Resource Usage Overview' in text,
            'Patient Inflow': 'Patient Inflow' in text or 'Patient Inflow (last 14 days)' in text,
        }
        print(url, r.status_code)
        for k,v in found.items():
            print(f"{k}: {v}")
    except Exception as e:
        print(url, 'ERROR', e)
