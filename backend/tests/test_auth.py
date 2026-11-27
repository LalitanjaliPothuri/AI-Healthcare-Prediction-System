import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register_and_login():
    email = 'testuser@example.com'
    password = 'secret123'
    response = client.post('/api/auth/register', json={'email': email, 'password': password, 'full_name': 'Test User', 'role': 'patient'})
    assert response.status_code == 200
    data = response.json()
    assert 'access_token' in data

    response = client.post('/api/auth/login', json={'email': email, 'password': password})
    assert response.status_code == 200
    assert 'access_token' in response.json()
