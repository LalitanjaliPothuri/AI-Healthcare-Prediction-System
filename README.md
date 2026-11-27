Project Public output render link: "https://nec-project3-9.onrender.com/"
AI-Powered Healthcare Prediction & Resource Management System

This repository contains a scaffold for an AI-driven healthcare platform.

Structure:
- backend/: FastAPI backend
- frontend/: React/Vite frontend

Next steps:
- Install backend dependencies and run FastAPI app
- Install frontend dependencies and start the UI
- Run tests and CI checks

Backend Quick Start:

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend Quick Start:

```bash
cd frontend
npm install
npm run dev
```

Test / CI:

- Backend: `cd backend && .venv\Scripts\activate && pytest`
- Frontend: `cd frontend && npm test`
