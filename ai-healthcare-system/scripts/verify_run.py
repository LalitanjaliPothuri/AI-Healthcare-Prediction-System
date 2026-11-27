"""Run the test suite and (optionally) persist ML models.

Usage:
    python scripts/verify_run.py
"""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_tests() -> int:
    print("Running pytest...")
    proc = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    return proc.returncode


def persist_models() -> int:
    print("Persisting models...")
    proc = subprocess.run([sys.executable, "scripts/persist_models.py"], cwd=ROOT)
    return proc.returncode


def main():
    rc = run_tests()
    if rc != 0:
        print(f"Tests failed (exit {rc}). Aborting model persistence.")
        sys.exit(rc)
    rc2 = persist_models()
    if rc2 != 0:
        print(f"Model persistence failed (exit {rc2}).")
        sys.exit(rc2)
    print("Verification complete: tests passed and models persisted.")


if __name__ == "__main__":
    main()
