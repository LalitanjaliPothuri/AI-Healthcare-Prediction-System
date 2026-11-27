from __future__ import annotations

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import re
from dataclasses import dataclass

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from . import data
from .ml import get_model_catalogue, predict_disease, predict_outcome
from .storage import (
    appointment_summary,
    authenticate_user,
    create_appointment,
    create_user,
    get_appointments_dataframe,
    get_documents_dataframe,
    get_users_dataframe,
    save_uploaded_document,
)


def _hero(title: str, subtitle: str, kicker: str = "Healthcare Intelligence") -> None:
    st.markdown(f"""
        <div class="dashboard-hero">
          <div class="hero-kicker">{kicker}</div>
          <div class="hero-title">{title}</div>
          <p class="hero-subtitle">{subtitle}</p>
        </div>
        """, unsafe_allow_html=True)


def render_overview() -> None:
    snapshot = data.get_snapshot()
    # write a marker file so we can detect whether this renderer executed
    try:
        with open("overview_rendered.txt", "w", encoding="utf-8") as fh:
            fh.write("Overview rendered\n")
    except Exception:
        pass
    overview = data.get_hospital_overview()
    _hero("AI-Powered Healthcare Prediction & Resource Management System", "A Streamlit command center for hospital operations.")
    cols = st.columns(5)
    metrics = list(overview.items())
    for col, (label, value) in zip(cols, metrics, strict=False):
        col.metric(label, value)

    # debug banner to confirm this renderer executed in Streamlit
    st.info("Overview visuals loaded: bed occupancy & patient inflow charts below")

    st.markdown("---")
    # allow user to explicitly load visuals if automatic rendering is not visible
    if "show_overview_visuals" not in st.session_state:
        # Enable visuals by default to aid debugging / visibility
        st.session_state["show_overview_visuals"] = True
    if st.button("Load Overview Visuals", key="load_overview_visuals"):
        st.session_state["show_overview_visuals"] = True

    left, right = st.columns([2, 1])
    with left:
        # Bed occupancy (always render)
        try:
            beds = data.get_beds()
            if beds is not None and not beds.empty:
                total = beds["Total"].sum()
                occupied = beds["Occupied"].sum()
                occupancy_pct = round(float(occupied) / float(total) * 100, 1) if total else 0.0
                st.subheader("Bed Occupancy")
                c1, c2 = st.columns([1.3, 1])
                with c1:
                    fig_beds = px.bar(beds, x="Bed Type", y=["Occupied", "Available"], barmode="group", title="Bed Occupancy")
                    fig_beds.update_layout(height=320)
                    try:
                        project_root = Path(__file__).resolve().parents[1]
                        fig_beds.write_html(str(project_root / "debug_beds.html"))
                    except Exception:
                        pass
                    st.plotly_chart(fig_beds)
                with c2:
                    st.metric("Bed Occupancy %", f"{occupancy_pct}%", f"{int(occupied)} / {int(total)}")
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=occupancy_pct,
                        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#ef476f"}},
                        number={"suffix": "%"},
                    ))
                    fig_gauge.update_layout(height=240, margin=dict(t=10, b=10, l=10, r=10))
                    st.plotly_chart(fig_gauge)
            else:
                st.write("No bed data available")
        except Exception:
            st.warning("Unable to render bed occupancy visualization")

        # Resource usage
        try:
            resources = data.get_resources()
            if resources is not None and not resources.empty:
                st.subheader("Resource Usage")
                fig_res = px.treemap(resources, path=["Resource"], values="Used", color="Remaining", title="Resource Usage")
                fig_res.update_layout(height=300)
                try:
                    project_root = Path(__file__).resolve().parents[1]
                    fig_res.write_html(str(project_root / "debug_resources.html"))
                except Exception:
                    pass
                st.plotly_chart(fig_res)
            else:
                st.write("No resource data available")
        except Exception:
            st.warning("Unable to render resource usage visualization")

        # Patient inflow
        try:
            series = data.make_patient_flow_series()
            if series is not None and not series.empty:
                st.subheader("Patient Inflow (last 14 days)")
                series = series.sort_values("Date")
                series["MA3"] = series["Inflow"].rolling(3, min_periods=1).mean()
                fig_flow = px.line(series, x="Date", y=["Inflow", "MA3"], labels={"value": "Patients", "variable": "Series"}, title="Patient Inflow")
                fig_flow.update_traces(mode="lines+markers")
                fig_flow.update_layout(height=320)
                try:
                    project_root = Path(__file__).resolve().parents[1]
                    fig_flow.write_html(str(project_root / "debug_flow.html"))
                except Exception:
                    pass
                st.plotly_chart(fig_flow)
            else:
                st.write("No patient flow data available")
        except Exception:
            st.warning("Unable to render patient inflow trend")

    with right:
        st.subheader("Service Availability")
        try:
            import requests

            def _check(url: str) -> tuple[str, str]:
                try:
                    r = requests.get(url, timeout=1.5)
                    return ("Up", f"{int(r.elapsed.total_seconds()*1000)} ms")
                except Exception:
                    return ("Down", "-")

            api_status, api_latency = _check("http://127.0.0.1:8000")
            ui_status, ui_latency = _check("http://127.0.0.1:8501")
        except Exception:
            api_status, api_latency = ("Unknown", "-")
            ui_status, ui_latency = ("Unknown", "-")

        st.metric("API (8000)", api_status, api_latency)
        st.metric("UI (8501)", ui_status, ui_latency)
        st.markdown("---")
        st.subheader("Snapshot")
        try:
            snap_df = pd.DataFrame(list(overview.items()), columns=["Metric", "Value"])
            st.dataframe(snap_df, hide_index=True)
        except Exception:
            st.write(overview)


def _download_csv_button(label: str, dataframe: pd.DataFrame, file_name: str) -> None:
    st.download_button(label, dataframe.to_csv(index=False).encode("utf-8"), file_name=file_name, mime="text/csv")


def _dataframe_to_pdf_bytes(title: str, dataframe: pd.DataFrame) -> bytes:
    output = BytesIO()
    document = SimpleDocTemplate(output, pagesize=landscape(letter), leftMargin=0.5 * inch, rightMargin=0.5 * inch, topMargin=0.6 * inch, bottomMargin=0.5 * inch, title=title)
    styles = getSampleStyleSheet()
    heading_style = ParagraphStyle("ExportHeading", parent=styles["Title"], fontSize=16, leading=20, textColor=colors.HexColor("#1f2937"), spaceAfter=10)
    body_style = ParagraphStyle("ExportBody", parent=styles["BodyText"], fontSize=9, leading=11, textColor=colors.HexColor("#374151"))
    story: list = [Paragraph(title, heading_style), Spacer(1, 0.12 * inch)]
    if dataframe.empty:
        story.append(Paragraph("No records available.", body_style))
    else:
        table_data = [list(dataframe.columns)]
        for _, row in dataframe.iterrows():
            table_data.append([Paragraph(str(value), body_style) for value in row.tolist()])
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("LEADING", (0, 0), (-1, -1), 10),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#cbd5e1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor("#eaf2f8")]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(table)
    document.build(story)
    return output.getvalue()


def _download_pdf_button(label: str, dataframe: pd.DataFrame, file_name: str, title: str) -> None:
    st.download_button(label, _dataframe_to_pdf_bytes(title, dataframe), file_name=file_name, mime="application/pdf")


def _chatbot_state() -> list[dict[str, str]]:
    if "medical_chat_messages" not in st.session_state:
        st.session_state["medical_chat_messages"] = [
            {
                "role": "assistant",
                "content": (
                    "I can help you interpret symptoms, explain common medical terms, and suggest what details to share with a clinician. "
                    "I am not a doctor; for emergencies seek immediate care."
                ),
            }
        ]
    return st.session_state["medical_chat_messages"]


def _append_chat_message(role: str, content: str) -> None:
    messages = _chatbot_state()
    messages.append({"role": role, "content": content})
    st.session_state["medical_chat_messages"] = messages[-20:]


def _find_keywords(message: str, keywords: list[str]) -> list[str]:
    lowered = message.lower()
    return [keyword for keyword in keywords if keyword in lowered]


def _health_follow_up_questions(message: str) -> list[str]:
    lowered = message.lower()
    questions: list[str] = []
    if any(term in lowered for term in ["pain", "ache", "pressure", "tightness"]):
        questions.append("Where exactly is the pain, and how severe is it on a 0-10 scale?")
    if any(term in lowered for term in ["fever", "cough", "cold", "sore throat"]):
        questions.append("How long have the symptoms been present, and do you have a fever reading?")
    if re.search(r"\b\d{1,2}\s?yo\b|age\s?\d{1,2}|\b\d{1,2}\s?years? old\b", lowered):
        questions.append("Thanks for the age detail; please also share any medications, allergies, and when the symptoms started.")
    if not questions:
        questions.extend(["When did this start, and what makes it better or worse?", "Do you have any allergies, current medicines, or chronic conditions I should know about?"])
    return questions[:3]


def _emergency_flags(message: str) -> list[str]:
    return _find_keywords(message, [
        "chest pain",
        "trouble breathing",
        "shortness of breath",
        "fainting",
        "severe bleeding",
        "stroke",
        "anaphylaxis",
    ])


def _medical_response(message: str) -> str:
    lowered = message.lower().strip()
    emergency = _emergency_flags(lowered)
    if emergency:
        return "This sounds urgent. Call emergency services or go to the nearest ER now."
    if any(term in lowered for term in ["fever", "cough", "sore throat", "runny nose"]):
        return "These symptoms often point to a respiratory or viral illness; please share duration and severity."
    if any(term in lowered for term in ["chest pain", "pressure", "tightness"]):
        return "Chest symptoms can be serious; seek urgent care if severe. Describe location and duration."
    return "I can help, but I need a bit more detail: main symptom, when it started, severity, age, and current meds."


def _get_recovery_series_fallback() -> pd.DataFrame:
    """Return a safe default recovery series if the data module doesn't provide one."""
    return pd.DataFrame({"Recovery Band": ["<48h", "48-72h", "3-7 days", ">7 days"], "Patients": [120, 85, 210, 34]})


def _safe_rerun() -> None:
    """Compatibility wrapper for Streamlit rerun across versions."""
    try:
        st.experimental_rerun()
    except Exception:
        # Fallback: toggle a session sentinel and stop execution so Streamlit
        # refreshes on next interaction.
        try:
            st.session_state["_needs_rerun"] = not st.session_state.get("_needs_rerun", False)
            st.stop()
        except Exception:
            return


def render_authentication() -> None:
    _hero("Authentication & User Management", "Secure sign-in and role-aware access.")
    user = st.session_state.get("auth_user")
    if user:
        st.success(f"Logged in as {user['full_name']} ({user['role']})")
    tabs = st.tabs(["Login", "Register", "Users"])
    with tabs[0]:
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login"):
            auth_user = authenticate_user(username, password)
            if auth_user:
                st.session_state["auth_user"] = auth_user
                st.success("Login successful")
                _safe_rerun()
            else:
                st.error("Invalid credentials")
    with tabs[1]:
        full_name = st.text_input("Full Name", key="register_full_name")
        new_username = st.text_input("Username", key="register_username")
        role = st.selectbox("Role", ["Patient", "Doctor", "Admin", "Hospital Staff"], key="register_role")
        new_password = st.text_input("Password", type="password", key="register_password")
        if st.button("Create Account"):
            if not full_name or not new_username or not new_password:
                st.error("All fields are required")
            else:
                created = create_user(new_username, full_name, role, new_password)
                if created:
                    st.success("Account created successfully")
                else:
                    st.error("Username already exists")
    with tabs[2]:
        users_df = get_users_dataframe()
        st.dataframe(users_df, hide_index=True)


def render_patient_management() -> None:
    _hero("Patient Management Module", "Capture patient identity, history, allergies, and uploaded reports.")
    patients = data.get_patients()
    c1, c2 = st.columns([1.2, 0.8])
    with c1:
        st.dataframe(patients, hide_index=True)
    with c2:
        st.metric("Registered Patients", len(patients))
        st.metric("Age Range", f"{patients['Age'].min()} - {patients['Age'].max()}")


def render_doctor_management() -> None:
    _hero("Doctor Management Module", "Maintain doctor profiles, schedules, and specializations.")
    doctors = data.get_doctors()
    left, right = st.columns([1.1, 0.9])
    with left:
        st.dataframe(doctors, hide_index=True)
    with right:
        dept_counts = doctors.groupby("Department")["Doctor ID"].count().reset_index(name="Doctors") if "Department" in doctors.columns else pd.DataFrame()
        if not dept_counts.empty:
            fig = px.bar(dept_counts, x="Department", y="Doctors", title="Doctors by Department", color="Doctors")
            fig.update_layout(height=360)
            st.plotly_chart(fig)


def render_appointments() -> None:
    _hero("Appointment Scheduling Module", "Patients select a doctor, choose a slot, and request approval.")
    appointments = get_appointments_dataframe()
    summary = appointment_summary()
    cols = st.columns(3)
    cols[0].metric("Appointments", summary["Appointments"])
    cols[1].metric("Pending", summary["Pending"])
    cols[2].metric("Approved", summary["Approved"])
    book_tab, list_tab = st.tabs(["Book Appointment", "Appointment List"])
    with book_tab:
        patient_name = st.text_input("Patient Name", key="appointment_patient_name")
        doctor_name = st.selectbox("Doctor", [d for d in data.get_doctors()["Name"]], key="appointment_doctor_name") if not data.get_doctors().empty else st.text_input("Doctor Name", key="appointment_doctor_name")
        department = st.text_input("Department", key="appointment_department")
        slot = st.text_input("Slot", placeholder="2026-06-15 10:30", key="appointment_slot")
        if st.button("Confirm Appointment"):
            if not patient_name or not slot:
                st.error("Patient name and slot are required")
            else:
                create_appointment(patient_name, doctor_name or "Unknown", department or "General", slot)
                st.success("Appointment booked and stored locally")
                _safe_rerun()
    with list_tab:
        st.dataframe(appointments, hide_index=True)


def render_ehr() -> None:
    _hero("Electronic Health Record (EHR)", "Centralized storage for prescriptions and reports.")
    upload_tab, archive_tab = st.tabs(["Upload Records", "Document Archive"])
    with upload_tab:
        patient_name = st.text_input("Patient Name", key="ehr_patient_name")
        document_type = st.selectbox("Document Type", ["Lab Report", "Prescription", "Diagnostic Scan", "Vaccination Record", "Treatment Note"], key="ehr_document_type")
        uploaded_file = st.file_uploader("Upload Document", type=["pdf", "png", "jpg", "jpeg", "csv", "txt", "docx"], key="ehr_upload")
        notes = st.text_area("Notes", placeholder="Add context for this EHR item", key="ehr_notes")
        if st.button("Save Document"):
            if not patient_name or uploaded_file is None:
                st.error("Patient name and file are required")
            else:
                saved = save_uploaded_document(patient_name, document_type, uploaded_file, notes)
                if saved:
                    st.success("Document saved to local EHR archive")
                    _safe_rerun()
                else:
                    st.error("Unable to save document")
    with archive_tab:
        documents = get_documents_dataframe()
        st.dataframe(documents, hide_index=True)


def render_disease_prediction() -> None:
    _hero("AI Disease Prediction Module", "Predict likely diseases from symptoms and measurements.")
    st.caption("Supported approaches: " + ", ".join(get_model_catalogue()))
    left, right = st.columns([0.95, 1.05])
    with left:
        age = st.slider("Age", 18, 90, 52)
        systolic = st.slider("Blood Pressure (Systolic)", 90, 200, 138)
        sugar = st.slider("Sugar Level", 70, 320, 176)
        cholesterol = st.slider("Cholesterol", 120, 360, 220)
        bmi = st.slider("BMI", 16.0, 45.0, 29.5)
        symptom_load = st.slider("Symptom Severity Score", 0, 10, 6)
        result = predict_disease(age, systolic, sugar, cholesterol, bmi, symptom_load)
        st.success(f"Predicted Disease: {result.disease}")
        st.metric("Disease Risk Score", f"{result.risk_score}%")
        st.metric("Severity Level", result.severity)
        st.metric("Best Model", f"{result.model_name} ({result.model_accuracy}%)")
    with right:
        disease_frame = pd.DataFrame({"Disease": ["Diabetes", "Heart Disease", "Kidney Disease", "Cancer Risk", "Low Risk"], "Use Case": ["Glucose and BMI patterns", "BP and cholesterol risk", "Renal markers and age", "High symptom and lab burden", "Normal check-up profile"]})
        st.dataframe(disease_frame, hide_index=True)


def render_treatment_recommendation() -> None:
    _hero("Treatment Recommendation Engine", "Suggest specialist pathways, diagnostic tests, and care plans.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Treatment Plan", "Care protocol")
    c2.metric("Specialist Recommendation", "Matched department")
    c3.metric("Diagnostic Tests", "Targeted workup")
    st.markdown("### Decision Flow")
    st.markdown("**AI Guidance:** Patient symptoms → disease prediction → severity ranking → treatment recommendations and specialist routing.")


def render_outcome_prediction() -> None:
    _hero("Patient Outcome Prediction Module", "Estimate recovery probability and stay duration.")
    left, right = st.columns([0.95, 1.05])
    with left:
        age = st.slider("Age ", 18, 90, 61)
        severity = st.slider("Condition Severity", 1, 10, 7)
        oxygen = st.slider("Oxygen Level", 70, 100, 91)
        comorbidities = st.slider("Comorbidity Count", 0, 5, 2)
        result = predict_outcome(age, severity, oxygen, comorbidities)
        st.success(f"Recovery Probability: {result.recovery_probability}%")
        st.metric("Expected Stay Duration", f"{result.stay_days} days")
        st.metric("ICU Requirement", result.icu_requirement)
        st.metric("Readmission Risk", result.readmission_risk)
        st.metric("Mortality Risk", result.mortality_risk)
    with right:
        st.info(f"Model: {result.model_name} (accuracy {result.model_accuracy}%)")


def render_bed_management() -> None:
    _hero("Bed Management System", "Track real-time availability and forecast demand.")
    beds = data.get_beds()
    c1, c2 = st.columns([1.1, 0.9])
    with c1:
        st.dataframe(beds, hide_index=True)
    with c2:
        fig = px.bar(beds, x="Bed Type", y=["Occupied", "Available"], barmode="group", title="Bed Occupancy Snapshot")
        fig.update_layout(height=360)
        st.plotly_chart(fig)


def render_staff_scheduling() -> None:
    _hero("Staff Scheduling Optimization", "Forecast peak load and align shifts to demand.")
    staff = data.get_staff()
    left, right = st.columns([1.1, 0.9])
    with left:
        st.dataframe(staff, hide_index=True)
    with right:
        fig = px.bar(staff, x="Role", y="Scheduled", color="Open Shifts", title="Staff Allocation")
        fig.update_layout(height=360)
        st.plotly_chart(fig)


def render_resource_allocation() -> None:
    _hero("Resource Allocation Module", "Forecast and distribute equipment where demand is highest.")
    resources = data.get_resources()
    c1, c2 = st.columns([1.1, 0.9])
    with c1:
        st.dataframe(resources, hide_index=True)
    with c2:
        fig = px.treemap(resources, path=["Resource"], values="Used", color="Remaining", title="Resource Usage Overview")
        fig.update_layout(height=360)
        st.plotly_chart(fig)


def render_report_analysis() -> None:
    _hero("Medical Report Analysis Module", "Inspect lab tests and flag abnormal findings.")
    reports = data.get_reports()
    left, right = st.columns([1.05, 0.95])
    with left:
        st.dataframe(reports, hide_index=True)
        _download_csv_button("Download Report Analysis CSV", reports, "report-analysis.csv")
    with right:
        risk_counts = reports["Risk"].value_counts().reset_index()
        risk_counts.columns = ["Risk", "Count"]
        fig = px.bar(risk_counts, x="Risk", y="Count", color="Risk", title="Report Risk Distribution")
        fig.update_layout(height=360)
        st.plotly_chart(fig)


def render_emergency_alerts() -> None:
    _hero("Emergency Alert System", "Trigger notifications when critical thresholds are breached.")
    alerts = data.make_alert_triggers()
    st.dataframe(alerts, hide_index=True)
    st.warning("Example rule: if oxygen level drops below 92%, notify the doctor, nurse, family contact, and emergency desk.")


def render_chatbot() -> None:
    _hero("AI Chatbot Assistant", "A conversational medical helper that asks follow-ups and flags urgent symptoms.")
    messages = _chatbot_state()
    left, right = st.columns([1.15, 0.85])
    with left:
        for message in messages:
            with st.chat_message(message["role"]):
                st.write(message["content"])
        user_prompt = st.chat_input("Describe the symptom, lab value, or question")
        if user_prompt:
            _append_chat_message("user", user_prompt)
            with st.chat_message("assistant"):
                with st.spinner("Analyzing the medical context..."):
                    reply = _medical_response(user_prompt)
                    follow_ups = _health_follow_up_questions(user_prompt)
                    response = reply + "\n\nTo help me narrow it down, answer these: " + " ".join([f"{i+1}. {q}" for i, q in enumerate(follow_ups)])
                    st.write(response)
                    _append_chat_message("assistant", response)
                    _safe_rerun()
    with right:
        st.subheader("Quick Prompts")
        quick_prompts = ["Explain my lab report in simple terms", "I have fever and cough for 3 days", "What does chest tightness mean?", "How do I understand high blood sugar?", "Help me decide if this is urgent"]
        for prompt in quick_prompts:
            if st.button(prompt):
                _append_chat_message("user", prompt)
                _append_chat_message("assistant", _medical_response(prompt) + "\n\n" + " ".join(_health_follow_up_questions(prompt)))
                _safe_rerun()


def render_analytics() -> None:
    _hero("Analytics & Dashboard Module", "Monitor patient trends, appointments, and resource signals.")
    series = data.make_patient_flow_series()
    try:
        recovery = data.make_recovery_series()
    except Exception:
        recovery = _get_recovery_series_fallback()
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(series, x="Date", y="Inflow", title="Daily Patient Inflow")
        fig.update_layout(height=340)
        st.plotly_chart(fig)
    with c2:
        fig = px.bar(recovery, x="Recovery Band", y="Patients", title="Recovery Distribution", color="Patients")
        fig.update_layout(height=340)
        st.plotly_chart(fig)

    # ML-driven insights across the patient population
    try:
        insights = data.make_model_insights()
        st.subheader("Model Insights: Population Predictions")
        c3, c4 = st.columns([1.2, 1])
        with c3:
            fig_disease = px.histogram(insights, x="Predicted Disease", title="Predicted Disease Mix")
            fig_disease.update_layout(height=360)
            st.plotly_chart(fig_disease)
        with c4:
            fig_risk = px.histogram(insights, x="Risk Score", nbins=20, title="Risk Score Distribution")
            fig_risk.update_layout(height=360)
            st.plotly_chart(fig_risk)

        st.markdown("---")
        c5, c6 = st.columns(2)
        with c5:
            fig_recovery = px.histogram(insights, x="Recovery Probability", nbins=20, title="Predicted Recovery Probability")
            fig_recovery.update_layout(height=300)
            st.plotly_chart(fig_recovery)
        with c6:
            icu_counts = insights["ICU Requirement"].value_counts().reset_index()
            icu_counts.columns = ["ICU Requirement", "Count"]
            fig_icu = px.pie(icu_counts, names="ICU Requirement", values="Count", title="ICU Requirement Mix")
            fig_icu.update_layout(height=300)
            st.plotly_chart(fig_icu)
    except Exception:
        st.warning("Unable to compute ML-driven insights for the analytics page.")


def render_notifications() -> None:
    _hero("Notification Module", "Send reminders, alerts, and report updates across channels.")
    notifications = data.get_notifications()
    st.dataframe(notifications, hide_index=True)


def render_admin_console() -> None:
    _hero("Admin Console", "Monitor local users, appointments, and exported records.")
    users_df = get_users_dataframe()
    appointments = get_appointments_dataframe()
    documents = get_documents_dataframe()
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Users", len(users_df))
        st.dataframe(users_df, hide_index=True)
        _download_csv_button("Download Users CSV", users_df, "admin-users.csv")
        _download_pdf_button("Download Users PDF", users_df, "admin-users.pdf", "Users Export")
    with c2:
        st.metric("Appointments", len(appointments))
        st.dataframe(appointments, hide_index=True)
        _download_csv_button("Download Appointments CSV", appointments, "admin-appointments.csv")
        _download_pdf_button("Download Appointments PDF", appointments, "admin-appointments.pdf", "Appointments Export")
    st.subheader("EHR Documents")
    st.dataframe(documents, hide_index=True)
    _download_csv_button("Download Documents CSV", documents, "admin-documents.csv")
    _download_pdf_button("Download Documents PDF", documents, "admin-documents.pdf", "Documents Export")


def render_reporting() -> None:
    _hero("Reporting Module", "Generate disease, resource usage, bed occupancy, and performance reports.")
    disease_stats = pd.DataFrame({"Disease": ["Diabetes", "Heart Disease", "Kidney Disease", "Cancer Risk", "Low Risk"], "Cases": [18, 11, 7, 4, 32]})
    # keep references instead of copying to reduce memory churn
    resource_usage = data.get_resources()
    bed_usage = data.get_beds()
    doctor_performance = pd.DataFrame({"Doctor": ["Dr. Priya Nair", "Dr. Sameer Joshi", "Dr. Ayesha Khan", "Dr. Rohit Sen", "Dr. Meera Iyer"], "Patients Seen": [34, 29, 26, 18, 41], "Avg Satisfaction": [4.8, 4.6, 4.7, 4.5, 4.9]})
    try:
        patient_recovery = data.make_recovery_series()
    except Exception:
        patient_recovery = _get_recovery_series_fallback()
    tabs = st.tabs(["Disease Statistics", "Resource Usage", "Bed Occupancy", "Doctor Performance", "Patient Recovery"])
    with tabs[0]:
        st.dataframe(disease_stats, hide_index=True)
        _download_csv_button("Download Disease CSV", disease_stats, "disease-statistics.csv")
    with tabs[1]:
        st.dataframe(resource_usage, hide_index=True)
        _download_csv_button("Download Resource CSV", resource_usage, "resource-usage.csv")
        # safe plotting: ensure numeric columns exist
        if not resource_usage.empty and "Used" in resource_usage.columns and "Remaining" in resource_usage.columns:
            try:
                fig = px.bar(resource_usage, x="Resource", y=["Used", "Remaining"], barmode="group", title="Resource Usage")
                fig.update_layout(height=360)
                st.plotly_chart(fig)
            except Exception:
                st.warning("Unable to render resource usage chart")
    with tabs[2]:
        st.dataframe(bed_usage, hide_index=True)
        _download_csv_button("Download Bed CSV", bed_usage, "bed-occupancy.csv")
        if not bed_usage.empty and all(col in bed_usage.columns for col in ["Bed Type", "Occupied", "Available"]):
            try:
                fig = px.bar(bed_usage, x="Bed Type", y=["Occupied", "Available"], barmode="group", title="Bed Occupancy")
                fig.update_layout(height=360)
                st.plotly_chart(fig)
            except Exception:
                st.warning("Unable to render bed occupancy chart")
    with tabs[3]:
        st.dataframe(doctor_performance, hide_index=True)
        _download_csv_button("Download Doctor CSV", doctor_performance, "doctor-performance.csv")
    with tabs[4]:
        st.dataframe(patient_recovery, hide_index=True)
        _download_csv_button("Download Recovery CSV", patient_recovery, "patient-recovery.csv")
        if not patient_recovery.empty and "Recovery Band" in patient_recovery.columns and "Patients" in patient_recovery.columns:
            try:
                fig = px.bar(patient_recovery, x="Recovery Band", y="Patients", color="Patients", title="Patient Recovery Distribution")
                fig.update_layout(height=360)
                st.plotly_chart(fig)
            except Exception:
                st.warning("Unable to render patient recovery chart")


def render_disease_prediction() -> None:
    _hero("AI Disease Prediction Module", "Predict likely diseases from symptoms and measurements.")
    st.caption("Supported approaches: " + ", ".join(get_model_catalogue()))
    left, right = st.columns([0.95, 1.05])
    with left:
        age = st.slider("Age", 18, 90, 52)
        systolic = st.slider("Blood Pressure (Systolic)", 90, 200, 138)
        sugar = st.slider("Sugar Level", 70, 320, 176)
        cholesterol = st.slider("Cholesterol", 120, 360, 220)
        bmi = st.slider("BMI", 16.0, 45.0, 29.5)
        symptom_load = st.slider("Symptom Severity Score", 0, 10, 6)
        result = predict_disease(age, systolic, sugar, cholesterol, bmi, symptom_load)
        st.success(f"Predicted Disease: {result.disease}")
        st.metric("Disease Risk Score", f"{result.risk_score}%")
        st.metric("Severity Level", result.severity)
        st.metric("Best Model", f"{result.model_name} ({result.model_accuracy}%)")
    with right:
        disease_frame = pd.DataFrame({"Disease": ["Diabetes", "Heart Disease", "Kidney Disease", "Cancer Risk", "Low Risk"], "Use Case": ["Glucose and BMI patterns", "BP and cholesterol risk", "Renal markers and age", "High symptom and lab burden", "Normal check-up profile"]})
        st.dataframe(disease_frame, hide_index=True)


def render_outcome_prediction() -> None:
    _hero("Patient Outcome Prediction Module", "Estimate recovery probability and stay duration.")
    left, right = st.columns([0.95, 1.05])
    with left:
        age = st.slider("Age ", 18, 90, 61)
        severity = st.slider("Condition Severity", 1, 10, 7)
        oxygen = st.slider("Oxygen Level", 70, 100, 91)
        comorbidities = st.slider("Comorbidity Count", 0, 5, 2)
        result = predict_outcome(age, severity, oxygen, comorbidities)
        st.success(f"Recovery Probability: {result.recovery_probability}%")
        st.metric("Expected Stay Duration", f"{result.stay_days} days")
        st.metric("ICU Requirement", result.icu_requirement)
        st.metric("Readmission Risk", result.readmission_risk)
        st.metric("Mortality Risk", result.mortality_risk)


def render_appointments() -> None:
    _hero("Appointment Scheduling Module", "Patients select a doctor, choose a slot, and request approval.")
    appointments = get_appointments_dataframe()
    summary = appointment_summary()
    cols = st.columns(3)
    cols[0].metric("Appointments", summary["Appointments"])
    cols[1].metric("Pending", summary["Pending"])
    cols[2].metric("Approved", summary["Approved"])
    book_tab, list_tab = st.tabs(["Book Appointment", "Appointment List"])
    with book_tab:
        patient_name = st.text_input("Patient Name", key="appointment_patient_name")
        doctor_name = st.text_input("Doctor Name", key="appointment_doctor_name")
        department = st.text_input("Department", key="appointment_department")
        slot = st.text_input("Slot", placeholder="2026-06-15 10:30", key="appointment_slot")
        if st.button("Confirm Appointment"):
            if not patient_name or not slot:
                st.error("Patient name and slot are required")
            else:
                create_appointment(patient_name, doctor_name or "Unknown", department or "General", slot)
                st.success("Appointment booked and stored locally")
                _safe_rerun()
    with list_tab:
        st.dataframe(appointments, hide_index=True)


def render_ehr() -> None:
    _hero("Electronic Health Record (EHR)", "Centralized storage for prescriptions and reports.")
    upload_tab, archive_tab = st.tabs(["Upload Records", "Document Archive"])
    with upload_tab:
        patient_name = st.text_input("Patient Name", key="ehr_patient_name")
        document_type = st.selectbox("Document Type", ["Lab Report", "Prescription", "Diagnostic Scan", "Vaccination Record", "Treatment Note"], key="ehr_document_type")
        uploaded_file = st.file_uploader("Upload Document", type=["pdf", "png", "jpg", "jpeg", "csv", "txt", "docx"], key="ehr_upload")
        notes = st.text_area("Notes", placeholder="Add context for this EHR item", key="ehr_notes")
        if st.button("Save Document"):
            if not patient_name or uploaded_file is None:
                st.error("Patient name and file are required")
            else:
                saved = save_uploaded_document(patient_name, document_type, uploaded_file, notes)
                if saved:
                    st.success("Document saved to local EHR archive")
                    _safe_rerun()
                else:
                    st.error("Unable to save document")
    with archive_tab:
        documents = get_documents_dataframe()
        st.dataframe(documents, hide_index=True)


PAGE_RENDERERS = {
    "Overview": render_overview,
    "Authentication & User Management": render_authentication,
    "Patient Management": render_patient_management,
    "Doctor Management": render_doctor_management,
    "Appointment Scheduling": render_appointments,
    "Electronic Health Record (EHR)": render_ehr,
    "AI Disease Prediction": render_disease_prediction,
    "Treatment Recommendation": render_treatment_recommendation,
    "Patient Outcome Prediction": render_outcome_prediction,
    "Bed Management": render_bed_management,
    "Staff Scheduling Optimization": render_staff_scheduling,
    "Resource Allocation": render_resource_allocation,
    "Medical Report Analysis": render_report_analysis,
    "Emergency Alert System": render_emergency_alerts,
    "AI Chatbot Assistant": render_chatbot,
    "Analytics & Dashboard": render_analytics,
    "Notification Module": render_notifications,
    "Admin Console": render_admin_console,
    "Reporting Module": render_reporting,
}
