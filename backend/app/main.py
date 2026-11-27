from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .auth import router as auth_router
from .patient_router import router as patient_router
from .doctor_router import router as doctor_router
from .appointments import router as appointments_router
from .home import router as home_router
from .ehr_router import router as ehr_router
from .prediction import router as prediction_router
from .treatment_recommendation import router as treatment_router
from .outcome_prediction import router as outcome_router
from .bed_forecasting import router as bed_router
from .staff_scheduling import router as staff_router
from .report_analysis import router as report_router
from .chatbot import router as chatbot_router
from .dashboards import router as dashboards_router
from .admin_router import router as admin_router
from .resource_router import router as resource_router
from .reports_router import router as reports_router

app = FastAPI(title="AI Healthcare Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth")
app.include_router(patient_router, prefix="/api/patients")
app.include_router(doctor_router, prefix="/api/doctors")
app.include_router(appointments_router, prefix="/api/appointments")
app.include_router(home_router, prefix="/")
app.include_router(ehr_router, prefix="/api/ehr")
app.include_router(prediction_router, prefix="/api/ai")
app.include_router(treatment_router, prefix="/api/treatment")
app.include_router(outcome_router, prefix="/api/outcome")
app.include_router(bed_router, prefix="/api/bed")
app.include_router(staff_router, prefix="/api/staff")
app.include_router(report_router, prefix="/api/report-analysis")
app.include_router(chatbot_router, prefix="/api/chatbot")
app.include_router(dashboards_router, prefix="/api/dashboards")
app.include_router(admin_router, prefix="/api/admin")
app.include_router(resource_router, prefix="/api/resources")
app.include_router(reports_router, prefix="/api/reports")


@app.get("/health")
async def health():
    return {"status": "ok"}
