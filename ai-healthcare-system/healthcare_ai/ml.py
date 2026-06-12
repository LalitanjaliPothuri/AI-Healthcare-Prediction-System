from __future__ import annotations

from dataclasses import dataclass
import joblib
import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODELS_DIR, exist_ok=True)


@dataclass(frozen=True)
class DiseasePredictionResult:
    disease: str
    risk_score: float
    severity: str
    model_name: str
    model_accuracy: float


@dataclass(frozen=True)
class OutcomePredictionResult:
    recovery_probability: float
    icu_requirement: str
    readmission_risk: str
    mortality_risk: str
    stay_days: float
    model_name: str
    model_accuracy: float
    duration_mae: float


def _disease_dataset(seed: int = 7):
    rng = np.random.default_rng(seed)
    samples = 900
    age = rng.integers(18, 85, samples)
    systolic = rng.integers(95, 190, samples)
    sugar = rng.integers(70, 320, samples)
    cholesterol = rng.integers(130, 340, samples)
    bmi = np.round(rng.normal(27, 5.5, samples).clip(16, 46), 1)
    symptom_load = rng.integers(0, 10, samples)
    score = (0.02 * (age - 45) + 0.03 * (systolic - 120) + 0.035 * (sugar - 110) + 0.02 * (cholesterol - 180) + 0.08 * (bmi - 24) + 0.55 * symptom_load)
    labels = np.where(score < 3.0, "Low Risk", np.where(score < 6.5, "Diabetes", np.where(score < 9.5, "Heart Disease", np.where(score < 12.5, "Kidney Disease", "Cancer Risk"))))
    features = np.column_stack([age, systolic, sugar, cholesterol, bmi, symptom_load])
    return features, labels


def _outcome_dataset(seed: int = 11):
    rng = np.random.default_rng(seed)
    samples = 700
    age = rng.integers(18, 88, samples)
    severity = rng.integers(1, 11, samples)
    oxygen = rng.integers(72, 100, samples)
    comorbidities = rng.integers(0, 5, samples)
    stay_days = np.round(2.5 + 0.18 * (age / 10) + 0.9 * severity + 0.12 * comorbidities + rng.normal(0, 1.4, samples), 1).clip(1, 28)
    recovery = np.where((oxygen > 92) & (severity < 5) & (comorbidities < 2), 1, 0)
    recovery = np.where(rng.random(samples) > 0.1, recovery, 1 - recovery)
    features = np.column_stack([age, severity, oxygen, comorbidities])
    return features, recovery, stay_days


def get_model_catalogue() -> list[str]:
    return ["Random Forest", "Decision Tree", "Logistic Regression"]


def predict_disease(age: int, systolic: int, sugar: int, cholesterol: int, bmi: float, symptom_load: int) -> DiseasePredictionResult:
    features, labels = _disease_dataset()
    x_train, x_test, y_train, y_test = train_test_split(features, labels, test_size=0.25, random_state=42, stratify=labels)
    models = {
        "Random Forest": RandomForestClassifier(n_estimators=120, random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=7, random_state=42),
        "Logistic Regression": LogisticRegression(max_iter=2000),
    }
    fitted = {}
    scores = {}
    for name, model in models.items():
        model.fit(x_train, y_train)
        fitted[name] = model
        scores[name] = accuracy_score(y_test, model.predict(x_test))
    best = max(scores, key=scores.get)
    best_model = fitted[best]
    inp = np.array([[age, systolic, sugar, cholesterol, bmi, symptom_load]])
    disease = str(best_model.predict(inp)[0])
    probs = best_model.predict_proba(inp)[0]
    risk_score = float(np.max(probs) * 100)
    severity = "High" if risk_score >= 75 else "Moderate" if risk_score >= 45 else "Low"
    return DiseasePredictionResult(disease=disease, risk_score=round(risk_score, 1), severity=severity, model_name=best, model_accuracy=round(float(scores[best] * 100), 1))


def _disease_model_path() -> str:
    return os.path.join(MODELS_DIR, "disease_model.joblib")


def _outcome_model_path() -> str:
    return os.path.join(MODELS_DIR, "outcome_classifier.joblib"), os.path.join(MODELS_DIR, "outcome_regressor.joblib")


def persist_best_disease_model() -> str:
    features, labels = _disease_dataset()
    x_train, x_test, y_train, y_test = train_test_split(features, labels, test_size=0.25, random_state=42, stratify=labels)
    model = RandomForestClassifier(n_estimators=180, random_state=42)
    model.fit(x_train, y_train)
    path = _disease_model_path()
    joblib.dump(model, path)
    return path


def load_disease_model():
    path = _disease_model_path()
    if os.path.exists(path):
        return joblib.load(path)
    return None


def predict_outcome(age: int, severity: int, oxygen: int, comorbidities: int) -> OutcomePredictionResult:
    features, recovery, stay_days = _outcome_dataset()
    x_train, x_test, y_train, y_test = train_test_split(features, recovery, test_size=0.25, random_state=7, stratify=recovery)
    s_train, s_test, d_train, d_test = train_test_split(features, stay_days, test_size=0.25, random_state=7)
    classifier = RandomForestClassifier(n_estimators=200, random_state=7)
    regressor = RandomForestRegressor(n_estimators=200, random_state=7)
    classifier.fit(x_train, y_train)
    regressor.fit(s_train, d_train)
    classification_accuracy = accuracy_score(y_test, classifier.predict(x_test))
    duration_mae = mean_absolute_error(d_test, regressor.predict(s_test))
    features_input = np.array([[age, severity, oxygen, comorbidities]])
    recovery_probability = float(classifier.predict_proba(features_input)[0][1] * 100)
    stay_prediction = float(regressor.predict(features_input)[0])
    icu_requirement = "Likely" if oxygen < 88 or severity > 8 else "Possible" if oxygen < 92 or severity > 6 else "Unlikely"
    readmission_risk = "High" if severity > 7 or comorbidities > 2 else "Moderate" if severity > 4 else "Low"
    mortality_risk = "High" if oxygen < 84 or severity > 9 else "Moderate" if oxygen < 90 else "Low"
    return OutcomePredictionResult(recovery_probability=round(recovery_probability, 1), icu_requirement=icu_requirement, readmission_risk=readmission_risk, mortality_risk=mortality_risk, stay_days=round(stay_prediction, 1), model_name="Random Forest", model_accuracy=round(classification_accuracy * 100, 1), duration_mae=round(duration_mae, 2))


def persist_outcome_models() -> tuple[str, str]:
    features, recovery, stay_days = _outcome_dataset()
    x_train, x_test, y_train, y_test = train_test_split(features, recovery, test_size=0.25, random_state=7, stratify=recovery)
    s_train, s_test, d_train, d_test = train_test_split(features, stay_days, test_size=0.25, random_state=7)
    clf = RandomForestClassifier(n_estimators=200, random_state=7)
    reg = RandomForestRegressor(n_estimators=200, random_state=7)
    clf.fit(x_train, y_train)
    reg.fit(s_train, d_train)
    clf_path, reg_path = _outcome_model_path()
    joblib.dump(clf, clf_path)
    joblib.dump(reg, reg_path)
    return clf_path, reg_path


def load_outcome_models():
    clf_path, reg_path = _outcome_model_path()
    clf = joblib.load(clf_path) if os.path.exists(clf_path) else None
    reg = joblib.load(reg_path) if os.path.exists(reg_path) else None
    return clf, reg
