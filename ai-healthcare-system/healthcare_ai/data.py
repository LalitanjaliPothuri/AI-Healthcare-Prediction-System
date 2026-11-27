from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class HospitalSnapshot:
    patients: pd.DataFrame
    doctors: pd.DataFrame
    appointments: pd.DataFrame
    beds: pd.DataFrame
    staff: pd.DataFrame
    resources: pd.DataFrame
    reports: pd.DataFrame
    notifications: pd.DataFrame


def _rng(seed: int = 42) -> np.random.Generator:
    return np.random.default_rng(seed)


def get_patients() -> pd.DataFrame:
    rng = _rng(11)
    names = [f"Patient {i}" for i in range(1, 251)]
    ages = rng.integers(18, 88, size=len(names))
    conditions = ["Diabetes", "Hypertension", "Asthma", "None"]
    rows = [[f"P-{1000 + i}", names[i], int(ages[i]), rng.choice(["Male","Female"]), rng.choice(conditions), "No significant history"] for i in range(len(names))]
    return pd.DataFrame(rows, columns=["Patient ID", "Name", "Age", "Gender", "Medical Conditions", "Family History"])


def get_doctors() -> pd.DataFrame:
    names = ["Dr. Priya Nair", "Dr. Sameer Joshi", "Dr. Ayesha Khan", "Dr. Rohit Sen", "Dr. Meera Iyer"]
    depts = ["Cardiology", "Endocrinology", "Nephrology", "Oncology", "General Medicine"]
    rows = [[f"D-{200 + i}", names[i % len(names)], depts[i % len(depts)], 5 + i, "MBBS"] for i in range(1, 21)]
    return pd.DataFrame(rows, columns=["Doctor ID", "Name", "Department", "Experience (Years)", "Qualification"])


def get_appointments() -> pd.DataFrame:
    patients = get_patients()
    doctors = get_doctors()
    rows = []
    for i in range(1, 61):
        rows.append([f"APT-{400 + i}", patients.iloc[i % len(patients)]['Name'], doctors.iloc[i % len(doctors)]['Name'], doctors.iloc[i % len(doctors)]['Department'], "Pending", f"2026-06-{12 + (i % 10):02d} 10:00"]) 
    return pd.DataFrame(rows, columns=["Appointment ID", "Patient", "Doctor", "Department", "Status", "Slot"])


def get_beds() -> pd.DataFrame:
    return pd.DataFrame([["General Ward", 120, 96, 24], ["ICU", 28, 24, 4]], columns=["Bed Type", "Total", "Occupied", "Available"])


def get_staff() -> pd.DataFrame:
    return pd.DataFrame([["Nurse", 42, 6], ["Technician", 18, 2]], columns=["Role", "Scheduled", "Open Shifts"])


def get_resources() -> pd.DataFrame:
    return pd.DataFrame([["Ventilators", 20, 16, 4], ["Oxygen Units", 60, 49, 11]], columns=["Resource", "Capacity", "Used", "Remaining"])


def get_reports() -> pd.DataFrame:
    return pd.DataFrame([["Blood Test", "Hemoglobin slightly low", "Moderate", "Check iron levels"]], columns=["Report Type", "Finding", "Risk", "Action"])


def get_notifications() -> pd.DataFrame:
    return pd.DataFrame([["Appointment Reminder", "SMS + Push", "Due today"]], columns=["Notification", "Channel", "Status"])


def get_snapshot() -> HospitalSnapshot:
    return HospitalSnapshot(
        patients=get_patients(),
        doctors=get_doctors(),
        appointments=get_appointments(),
        beds=get_beds(),
        staff=get_staff(),
        resources=get_resources(),
        reports=get_reports(),
        notifications=get_notifications(),
    )


def get_hospital_overview() -> dict[str, float]:
    beds = get_beds()
    resources = get_resources()
    appointments = get_appointments()
    patients = get_patients()
    return {
        "Patients": float(len(patients)),
        "Doctors": float(len(get_doctors())),
        "Appointments": float(len(appointments)),
        "Bed Occupancy %": round(float(beds["Occupied"].sum() / beds["Total"].sum() * 100), 1),
        "Resource Utilization %": round(float(resources["Used"].sum() / resources["Capacity"].sum() * 100), 1),
    }


def make_patient_flow_series() -> pd.DataFrame:
    dates = pd.date_range("2026-06-01", periods=14, freq="D")
    inflow = np.array([52, 54, 58, 63, 67, 72, 70, 66, 74, 79, 82, 78, 84, 88])
    discharges = inflow - np.random.default_rng(1).integers(6, 12, size=len(inflow))
    return pd.DataFrame({"Date": dates, "Inflow": inflow, "Discharges": discharges})


def make_recovery_series() -> pd.DataFrame:
    """Return a small summary DataFrame used for reporting recovery distribution.

    This function is intentionally lightweight and deterministic to keep Streamlit
    rendering fast. It returns coarse recovery bands suitable for charts and CSVs.
    """
    # Simple deterministic buckets for demo purposes
    bands = ["<48h", "48-72h", "3-7 days", ">7 days"]
    patients = [250, 85, 210, 34]
    return pd.DataFrame({"Recovery Band": bands, "Patients": patients})


def make_model_insights(seed: int = 23) -> pd.DataFrame:
    """Run lightweight ML predictions for each synthetic patient and return
    an insights DataFrame used to drive dashboard visuals.
    """
    from .ml import predict_disease, predict_outcome

    patients = get_patients()
    rng = _rng(seed)
    rows = []
    for _, row in patients.iterrows():
        age = int(row["Age"])
        systolic = int(rng.integers(95, 160))
        sugar = int(rng.integers(70, 220))
        cholesterol = int(rng.integers(130, 280))
        bmi = float(np.round(rng.normal(26, 4), 1))
        symptom_load = int(rng.integers(0, 10))

        disease_res = predict_disease(age, systolic, sugar, cholesterol, bmi, symptom_load)
        outcome_res = predict_outcome(age,  max(1, int(rng.integers(1, 10))), int(rng.integers(72, 100)), int(rng.integers(0, 4)))

        rows.append({
            "Patient ID": row["Patient ID"],
            "Name": row["Name"],
            "Age": age,
            "Predicted Disease": disease_res.disease,
            "Risk Score": disease_res.risk_score,
            "Disease Severity": disease_res.severity,
            "Recovery Probability": outcome_res.recovery_probability,
            "ICU Requirement": outcome_res.icu_requirement,
        })

    return pd.DataFrame(rows)


def make_alert_triggers() -> pd.DataFrame:
    """Produce example alert triggers for the emergency alerts module."""
    alerts = [
        ["Low Oxygen Detected", "High", "2026-06-12 08:34"],
        ["High Heart Rate", "Medium", "2026-06-12 09:12"],
        ["Critical Lab Value", "High", "2026-06-11 17:45"],
    ]
    return pd.DataFrame(alerts, columns=["Alert", "Severity", "Triggered At"])
