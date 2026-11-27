"""Persist trained ML models to disk using healthcare_ai.ml helpers."""
import sys
from pathlib import Path

# ensure package root is on sys.path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from healthcare_ai import ml


def main() -> None:
    print("Persisting disease model...")
    path = ml.persist_best_disease_model()
    print(f"Disease model persisted to: {path}")
    print("Persisting outcome models (classifier + regressor)...")
    clf_path, reg_path = ml.persist_outcome_models()
    print(f"Outcome classifier persisted to: {clf_path}")
    print(f"Outcome regressor persisted to: {reg_path}")


if __name__ == "__main__":
    main()
