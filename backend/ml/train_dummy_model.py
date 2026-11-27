"""Train a simple dummy model and save it to ../ml_models/diabetes_model.joblib
"""
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.datasets import make_classification
import joblib
import os

X, y = make_classification(n_samples=1000, n_features=5, n_informative=3, n_classes=2, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestClassifier(n_estimators=50, random_state=42)
model.fit(X_train, y_train)

out_dir = os.path.join(os.path.dirname(__file__), '..', 'ml_models')
os.makedirs(out_dir, exist_ok=True)
joblib.dump(model, os.path.join(out_dir, 'diabetes_model.joblib'))
print('Model trained and saved to', os.path.join(out_dir, 'diabetes_model.joblib'))
