import tempfile
from pathlib import Path

from healthcare_ai import storage


def test_user_creation_and_auth(tmp_path: Path):
    # point DB_PATH to a temp file
    temp_db = tmp_path / "test_hospital.db"
    storage.DB_PATH = temp_db
    storage.initialize_database()
    created = storage.create_user("testuser", "Test User", "Patient", "pass123")
    assert created is True
    auth = storage.authenticate_user("testuser", "pass123")
    assert auth is not None
    assert auth["username"] == "testuser"
