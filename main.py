"""
Main entry point for Arogya Sathi Digital Hub FastAPI application
Converted from: Express app.js or server.js (main entry point)
Original Express equivalent: 
  const app = express();
  app.use('/api/auth', authRoutes);
  app.use('/api/users', userRoutes);
"""
from fastapi import FastAPI, Request, Form, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv
from typing import Optional

from app.routers import auth, users, reports, appointments, qrcode
from app.middleware.error_handler import (
    validation_exception_handler,
    http_exception_handler,
    generic_exception_handler
)
from app.config.database import init_db
from app.services.auth_service import authenticate_user
from app.models.user import UserLogin
from app.config.database import get_collection
from fastapi.exceptions import RequestValidationError
from starlette.middleware.sessions import SessionMiddleware

# Load environment variables
load_dotenv()

# Setup templates
templates = Jinja2Templates(directory="templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown"""
    # Startup
    await init_db()
    yield
    # Shutdown
    pass


# Create FastAPI app
app = FastAPI(
    title="Arogya Sathi Digital Hub",
    description="Healthcare management system",
    version="1.0.0",
    lifespan=lifespan
)

# Session middleware for web authentication
app.add_middleware(SessionMiddleware, secret_key=os.getenv("JWT_SECRET", "your-secret-key-change-in-production"))

# CORS middleware - equivalent to Express cors()
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:8080").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (if needed)
# app.mount("/static", StaticFiles(directory="static"), name="static")

# Error handler middleware - equivalent to Express error handler
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# Include routers - equivalent to Express app.use('/api/auth', authRoutes)
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(reports.router, prefix="/api/reports", tags=["Medical Reports"])
app.include_router(appointments.router, prefix="/api/appointments", tags=["Appointments"])
app.include_router(qrcode.router, prefix="/api/qrcode", tags=["QR Code"])


# Web routes - Converted from React frontend
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Landing page - converted from src/pages/LandingPage.tsx"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page - converted from src/pages/LoginPage.tsx"""
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@app.post("/login")
async def login_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)
):
    """Handle login form submission"""
    login_data = UserLogin(email=email, password=password, role=role)
    result = await authenticate_user(login_data)
    
    if not result:
        return templates.TemplateResponse(
            "login.html", 
            {"request": request, "error": "Invalid email, password, or role"}
        )
    
    # Convert datetime objects to strings for session storage (JSON serializable)
    user_data = result["user"].copy()
    if "created_at" in user_data and user_data["created_at"]:
        if hasattr(user_data["created_at"], "isoformat"):
            user_data["created_at"] = user_data["created_at"].isoformat()
        else:
            user_data["created_at"] = str(user_data["created_at"])
    
    # Store user in session (only JSON-serializable data)
    request.session["user"] = user_data
    request.session["token"] = result["token"]
    
    # Redirect based on role
    if result["user"]["role"] == "doctor":
        return RedirectResponse(url="/doctor/dashboard", status_code=303)
    else:
        return RedirectResponse(url="/patient/dashboard", status_code=303)


@app.post("/logout")
async def logout_post(request: Request):
    """Handle logout"""
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)


@app.get("/patient/dashboard", response_class=HTMLResponse)
async def patient_dashboard(request: Request):
    """Patient dashboard - converted from src/pages/patient/Dashboard.tsx"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    # Check for QR code generation success message
    qr_generated = request.session.pop("qr_generated", None)
    error_msg = request.session.pop("error", None)
    
    # Fetch appointments and reports
    # Ensure consistent string comparison
    patient_id = str(user["id"])
    appointments_list = get_collection("appointments")
    patient_appointments_raw = [a for a in appointments_list if str(a.patient_id) == patient_id]
    
    reports_list = get_collection("reports")
    patient_reports_raw = [r for r in reports_list if str(r.patient_id) == patient_id]
    
    # Debug: Print for troubleshooting
    # print(f"Patient ID from session: {patient_id}, Type: {type(patient_id)}")
    # print(f"All reports patient_ids: {[str(r.patient_id) for r in reports_list]}")
    # print(f"Filtered reports count: {len(patient_reports_raw)}")
    
    # Convert to dicts and enrich with names
    patient_appointments = []
    for appt in patient_appointments_raw:
        doctor = next((d for d in get_collection("doctors") if d.id == appt.doctor_id), None)
        appt_dict = {
            "id": appt.id,
            "patient_id": appt.patient_id,
            "doctor_id": appt.doctor_id,
            "doctor_name": doctor.name if doctor else "Unknown Doctor",
            "date": appt.date.strftime("%a, %d %b %Y %H:%M") if hasattr(appt.date, 'strftime') else str(appt.date),
            "status": appt.status,
            "total_fee": appt.total_fee,
            "qr_code": getattr(appt, "qr_code", None),
            "qr_expiry_time": getattr(appt, "qr_expiry_time", None)
        }
        patient_appointments.append(appt_dict)
    
    patient_reports = []
    for report in patient_reports_raw:
        doctor = next((d for d in get_collection("doctors") if d.id == report.doctor_id), None)
        report_dict = {
            "id": report.id,
            "patient_id": report.patient_id,
            "doctor_id": report.doctor_id,
            "doctor_name": doctor.name if doctor else "Unknown Doctor",
            "hospital_name": report.hospital_name,
            "diagnosis": report.diagnosis,
            "prescription": report.prescription,
            "notes": getattr(report, "notes", None),
            "created_at": report.created_at.strftime("%Y-%m-%d") if hasattr(report.created_at, 'strftime') else str(report.created_at)
        }
        patient_reports.append(report_dict)
    
    return templates.TemplateResponse(
        "patient/dashboard.html",
        {
            "request": request,
            "user": user,
            "appointments": patient_appointments,
            "reports": patient_reports,
            "qr_generated": qr_generated,
            "error": error_msg
        }
    )


@app.get("/doctor/dashboard", response_class=HTMLResponse)
async def doctor_dashboard(request: Request):
    """Doctor dashboard - converted from src/pages/doctor/Dashboard.tsx"""
    user = request.session.get("user")
    if not user or user.get("role") != "doctor":
        return RedirectResponse(url="/login", status_code=303)
    
    from datetime import datetime, timedelta
    
    # Fetch appointments
    appointments_list = get_collection("appointments")
    doctor_appointments_raw = [a for a in appointments_list if a.doctor_id == user["id"]]
    
    # Convert to dicts and enrich with patient names
    doctor_appointments = []
    for appt in doctor_appointments_raw:
        patient = next((p for p in get_collection("patients") if p.id == appt.patient_id), None)
        appt_dict = {
            "id": appt.id,
            "patient_id": appt.patient_id,
            "doctor_id": appt.doctor_id,
            "patient_name": patient.name if patient else "Unknown Patient",
            "date": appt.date.strftime("%a, %d %b %Y %H:%M") if hasattr(appt.date, 'strftime') else str(appt.date),
            "status": appt.status,
            "total_fee": appt.total_fee,
            "qr_code": getattr(appt, "qr_code", None),
            "qr_expiry_time": getattr(appt, "qr_expiry_time", None)
        }
        doctor_appointments.append(appt_dict)
    
    # Calculate earnings from appointments and reports
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Calculate from appointments
    today_earnings = 0
    week_earnings = 0
    month_earnings = 0
    
    for appt in doctor_appointments_raw:
        appt_date = appt.date.date() if hasattr(appt.date, 'date') else datetime.fromisoformat(str(appt.date)).date() if isinstance(appt.date, str) else datetime.now().date()
        
        if appt_date == today:
            today_earnings += appt.total_fee
        if appt_date >= week_ago:
            week_earnings += appt.total_fee
        if appt_date >= month_ago:
            month_earnings += appt.total_fee
    
    # Add earnings from reports (assuming ₹50 per report)
    reports_list = get_collection("reports")
    doctor_reports = [r for r in reports_list if r.doctor_id == user["id"]]
    report_fee = 50  # Extra fee for creating reports
    
    for report in doctor_reports:
        report_date = report.created_at.date() if hasattr(report.created_at, 'date') else datetime.fromisoformat(str(report.created_at)).date() if isinstance(report.created_at, str) else datetime.now().date()
        
        if report_date == today:
            today_earnings += report_fee
        if report_date >= week_ago:
            week_earnings += report_fee
        if report_date >= month_ago:
            month_earnings += report_fee
    
    earnings = {
        "today": today_earnings,
        "week": week_earnings,
        "month": month_earnings
    }
    
    return templates.TemplateResponse(
        "doctor/dashboard.html",
        {
            "request": request,
            "user": user,
            "appointments": doctor_appointments,
            "earnings": earnings
        }
    )


# QR Code Generation (Web route for patient)
@app.post("/patient/generate-qr")
async def generate_qr_web(request: Request, appointment_id: str = Form(...)):
    """Generate QR code for appointment - web route"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    # Verify appointment belongs to patient
    appointments_list = get_collection("appointments")
    appointment = next((a for a in appointments_list if a.id == appointment_id and a.patient_id == user["id"]), None)
    
    if not appointment:
        return templates.TemplateResponse(
            "patient/dashboard.html",
            {
                "request": request,
                "user": user,
                "appointments": [],
                "reports": [],
                "error": "Appointment not found"
            }
        )
    
    # Generate QR code
    from app.services.qrcode_service import generate_qr_code
    qr_data = generate_qr_code(appointment_id)
    
    # Update appointment with QR code (Pydantic models don't allow direct assignment)
    # We need to create a new appointment object or use model_dump
    # For now, we'll update the in-memory list directly
    from app.models.appointment import Appointment
    appointments_list = get_collection("appointments")
    for idx, appt in enumerate(appointments_list):
        if appt.id == appointment_id:
            # Create updated appointment dict
            appt_dict = {
                "id": appt.id,
                "patient_id": appt.patient_id,
                "doctor_id": appt.doctor_id,
                "date": appt.date,
                "status": appt.status,
                "total_fee": appt.total_fee,
                "qr_code": qr_data["qr_code"],
                "qr_expiry_time": qr_data["expiry_time"]
            }
            # Replace in list
            appointments_list[idx] = Appointment(**appt_dict)
            break
    
    # Redirect back with success message
    request.session["qr_generated"] = qr_data["qr_code"]
    return RedirectResponse(url="/patient/dashboard", status_code=303)


# QR Code Validation (Web route for doctor)
@app.post("/doctor/validate-qr")
async def validate_qr_web(request: Request, qr_code: str = Form(...)):
    """Validate QR code - web route for doctor"""
    user = request.session.get("user")
    if not user or user.get("role") != "doctor":
        return RedirectResponse(url="/login", status_code=303)
    
    from app.services.qrcode_service import validate_qr_code
    validation_result = validate_qr_code(qr_code)
    
    if not validation_result:
        # Fetch appointments for error display
        appointments_list = get_collection("appointments")
        doctor_appointments_raw = [a for a in appointments_list if a.doctor_id == user["id"]]
        doctor_appointments = []
        for appt in doctor_appointments_raw:
            patient = next((p for p in get_collection("patients") if p.id == appt.patient_id), None)
            appt_dict = {
                "id": appt.id,
                "patient_id": appt.patient_id,
                "doctor_id": appt.doctor_id,
                "patient_name": patient.name if patient else "Unknown Patient",
                "date": appt.date.strftime("%a, %d %b %Y %H:%M") if hasattr(appt.date, 'strftime') else str(appt.date),
                "status": appt.status,
                "total_fee": appt.total_fee
            }
            doctor_appointments.append(appt_dict)
            
        return templates.TemplateResponse(
            "doctor/dashboard.html",
            {
                "request": request,
                "user": user,
                "appointments": doctor_appointments,
                "earnings": {"today": 850, "week": 3200, "month": 12500},
                "error": "Invalid or expired QR code"
            }
        )
    
    # Store validated patient info in session for report creation
    appointments_list = get_collection("appointments")
    appointment = next((a for a in appointments_list if a.id == validation_result["appointment_id"]), None)
    
    if appointment:
        request.session["validated_patient_id"] = appointment.patient_id
        request.session["validated_appointment_id"] = appointment.id
        patient = next((p for p in get_collection("patients") if p.id == appointment.patient_id), None)
        if patient:
            request.session["validated_patient_name"] = patient.name
    
    return RedirectResponse(url="/doctor/create-report", status_code=303)


# Find Doctors Page
@app.get("/patient/find-doctors", response_class=HTMLResponse)
async def find_doctors(request: Request):
    """Find doctors page"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    doctors_list = get_collection("doctors")
    doctors = []
    for doctor in doctors_list:
        doctor_dict = {
            "id": doctor.id,
            "name": doctor.name,
            "email": doctor.email,
            "specialization": doctor.specialization,
            "hospital": getattr(doctor, "hospital", None),
            "consultation_fee": doctor.consultation_fee
        }
        doctors.append(doctor_dict)
    
    return templates.TemplateResponse(
        "patient/find_doctors.html",
        {
            "request": request,
            "user": user,
            "doctors": doctors
        }
    )


# Book Appointment Page - GET
@app.get("/patient/book-appointment", response_class=HTMLResponse)
async def book_appointment_page(request: Request, doctor_id: Optional[str] = Query(None)):
    """Book appointment page"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    doctors_list = get_collection("doctors")
    doctors = []
    for doctor in doctors_list:
        doctor_dict = {
            "id": doctor.id,
            "name": doctor.name,
            "email": doctor.email,
            "specialization": doctor.specialization,
            "hospital": getattr(doctor, "hospital", None),
            "consultation_fee": doctor.consultation_fee
        }
        doctors.append(doctor_dict)
    
    selected_doctor = None
    if doctor_id:
        selected_doctor = next((d for d in doctors if d["id"] == doctor_id), None)
    
    # Set minimum date to today
    from datetime import datetime, timedelta
    min_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    
    return templates.TemplateResponse(
        "patient/book_appointment.html",
        {
            "request": request,
            "user": user,
            "doctors": doctors,
            "selected_doctor": selected_doctor,
            "selected_doctor_id": doctor_id or "",
            "min_date": min_date,
            "error": None
        }
    )


# Book Appointment Page - POST
@app.post("/patient/book-appointment")
async def book_appointment_post(
    request: Request,
    doctor_id: str = Form(...),
    date: str = Form(...),
    notes: str = Form(default="")
):
    """Process appointment booking"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    from datetime import datetime, timedelta
    from app.models.appointment import Appointment, AppointmentStatus
    import uuid
    
    try:
        # Parse date - handle both with and without timezone
        try:
            if 'T' in date:
                # Remove timezone info if present for local datetime
                date_clean = date.split('+')[0].split('Z')[0]
                appointment_date = datetime.fromisoformat(date_clean)
            else:
                appointment_date = datetime.fromisoformat(date)
        except ValueError:
            # Try alternative format
            appointment_date = datetime.strptime(date, "%Y-%m-%dT%H:%M")
        
        # Get doctor to get consultation fee
        doctor = next((d for d in get_collection("doctors") if d.id == doctor_id), None)
        if not doctor:
            return templates.TemplateResponse(
                "patient/book_appointment.html",
                {
                    "request": request,
                    "user": user,
                    "doctors": [],
                    "selected_doctor": None,
                    "selected_doctor_id": "",
                    "min_date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
                    "error": "Doctor not found"
                }
            )
        
        # Create appointment
        new_appointment = Appointment(
            id=str(uuid.uuid4()),
            patient_id=user["id"],
            doctor_id=doctor_id,
            date=appointment_date,
            status="scheduled",
            total_fee=doctor.consultation_fee
        )
        
        # Add to database
        appointments_list = get_collection("appointments")
        appointments_list.append(new_appointment)
        
        return RedirectResponse(url="/patient/dashboard", status_code=303)
    except Exception as e:
        doctors_list = get_collection("doctors")
        doctors = []
        for doc in doctors_list:
            doctors.append({
                "id": doc.id,
                "name": doc.name,
                "specialization": doc.specialization,
                "hospital": getattr(doc, "hospital", None),
                "consultation_fee": doc.consultation_fee
            })
        
        return templates.TemplateResponse(
            "patient/book_appointment.html",
            {
                "request": request,
                "user": user,
                "doctors": doctors,
                "selected_doctor": None,
                "selected_doctor_id": doctor_id,
                "min_date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
                "error": f"Error booking appointment: {str(e)}"
            }
        )


    # View All Patient Reports
@app.get("/patient/reports", response_class=HTMLResponse)
async def patient_reports(request: Request):
    """View all reports for patient"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    # Ensure consistent string comparison
    patient_id = str(user["id"])
    reports_list = get_collection("reports")
    patient_reports_raw = [r for r in reports_list if str(r.patient_id) == patient_id]
    
    # Convert to dicts and enrich with doctor names
    reports = []
    for report in patient_reports_raw:
        doctor = next((d for d in get_collection("doctors") if d.id == report.doctor_id), None)
        report_dict = {
            "id": report.id,
            "patient_id": report.patient_id,
            "doctor_id": report.doctor_id,
            "doctor_name": doctor.name if doctor else "Unknown Doctor",
            "hospital_name": report.hospital_name,
            "diagnosis": report.diagnosis,
            "prescription": report.prescription,
            "notes": getattr(report, "notes", None),
            "created_at": report.created_at.strftime("%Y-%m-%d") if hasattr(report.created_at, 'strftime') else str(report.created_at)
        }
        reports.append(report_dict)
    
    # Sort by created_at descending (newest first)
    reports.sort(key=lambda x: x["created_at"], reverse=True)
    
    return templates.TemplateResponse(
        "patient/reports.html",
        {
            "request": request,
            "user": user,
            "reports": reports
        }
    )


# View Patient Report
@app.get("/patient/report/{report_id}", response_class=HTMLResponse)
async def view_report(request: Request, report_id: str):
    """View a specific medical report"""
    user = request.session.get("user")
    if not user or user.get("role") != "patient":
        return RedirectResponse(url="/login", status_code=303)
    
    reports_list = get_collection("reports")
    patient_id = str(user["id"])
    report = next((r for r in reports_list if r.id == report_id and str(r.patient_id) == patient_id), None)
    
    if not report:
        return templates.TemplateResponse(
            "notfound.html",
            {"request": request, "message": "Report not found"}
        )
    
    # Enrich with doctor info
    doctor = next((d for d in get_collection("doctors") if d.id == report.doctor_id), None)
    report_dict = {
        "id": report.id,
        "patient_id": report.patient_id,
        "doctor_id": report.doctor_id,
        "doctor_name": doctor.name if doctor else "Unknown Doctor",
        "hospital_name": report.hospital_name,
        "diagnosis": report.diagnosis,
        "prescription": report.prescription,
        "notes": getattr(report, "notes", None),
        "created_at": report.created_at.strftime("%Y-%m-%d") if hasattr(report.created_at, 'strftime') else str(report.created_at),
        "letterhead": getattr(report, "letterhead", None)
    }
    
    return templates.TemplateResponse(
        "patient/view_report.html",
        {
            "request": request,
            "user": user,
            "report": report_dict
        }
    )


# Create Report - GET (Show form)
@app.get("/doctor/create-report", response_class=HTMLResponse)
async def create_report_page(
    request: Request,
    patient_id: Optional[str] = Query(None),
    patient_name: Optional[str] = Query(None)
):
    """Show create report form"""
    user = request.session.get("user")
    if not user or user.get("role") != "doctor":
        return RedirectResponse(url="/login", status_code=303)
    
    # Priority: 1. Query params (from appointment link), 2. Session (from QR validation), 3. Empty
    validated_patient_id = request.session.get("validated_patient_id")
    validated_patient_name = request.session.get("validated_patient_name", "")
    
    # Use query params if provided (from appointment link), otherwise use session data
    final_patient_id = patient_id if patient_id else (validated_patient_id or "")
    final_patient_name = patient_name if patient_name else validated_patient_name
    
    return templates.TemplateResponse(
        "doctor/create_report.html",
        {
            "request": request,
            "user": user,
            "patient_id": final_patient_id,
            "patient_name": final_patient_name,
            "error": None
        }
    )


# Create Report - POST (Process form)
@app.post("/doctor/create-report")
async def create_report_post(
    request: Request,
    patient_id: str = Form(...),
    patient_name: str = Form(...),
    hospital_name: str = Form(...),
    diagnosis: str = Form(...),
    prescription: str = Form(...),
    notes: str = Form(default=""),
    use_letterhead: bool = Form(default=True)
):
    """Process report creation form"""
    user = request.session.get("user")
    if not user or user.get("role") != "doctor":
        return RedirectResponse(url="/login", status_code=303)
    
    # Create report
    from app.models.report import MedicalReportCreate
    from app.services.report_service import create_report
    
    # Priority: 1. Use validated_patient_id from QR code session (if available)
    #           2. Use form patient_id if no QR validation
    # This ensures sync: if QR was validated, use that patient_id so report appears in patient dashboard
    validated_patient_id = request.session.get("validated_patient_id")
    validated_patient_name = request.session.get("validated_patient_name")
    
    # Use validated patient_id from QR if available, otherwise use form input
    if validated_patient_id:
        final_patient_id = str(validated_patient_id)
        # Use validated name if available, otherwise use form name, or lookup
        if validated_patient_name:
            final_patient_name = validated_patient_name
        elif patient_name and patient_name.strip():
            final_patient_name = str(patient_name).strip()
        else:
            patient = next((p for p in get_collection("patients") if p.id == final_patient_id), None)
            final_patient_name = patient.name if patient else "Unknown Patient"
    else:
        # No QR validation - use form input
        final_patient_id = str(patient_id).strip() if patient_id else ""
        final_patient_name = str(patient_name).strip() if patient_name else ""
        
        # Validate patient_id is not empty
        if not final_patient_id:
            return templates.TemplateResponse(
                "doctor/create_report.html",
                {
                    "request": request,
                    "user": user,
                    "patient_id": "",
                    "patient_name": "",
                    "error": "Patient ID is required"
                }
            )
        
        # If patient name is empty, look it up from database
        if not final_patient_name:
            patient = next((p for p in get_collection("patients") if p.id == final_patient_id), None)
            if patient:
                final_patient_name = patient.name
            else:
                final_patient_name = "Unknown Patient"
    
    report_data = MedicalReportCreate(
        patient_id=final_patient_id,
        patient_name=final_patient_name,
        hospital_name=hospital_name,
        diagnosis=diagnosis,
        prescription=prescription,
        notes=notes if notes else None,
        use_letterhead=use_letterhead
    )
    
    try:
        # Clear session BEFORE creating report to ensure we use form values
        # This prevents any session data from interfering with form submission
        request.session.pop("validated_patient_id", None)
        request.session.pop("validated_appointment_id", None)
        request.session.pop("validated_patient_name", None)
        
        # Create report - using form values directly (patient_id and patient_name from form)
        new_report = create_report(report_data, user["id"])
        
        return RedirectResponse(url="/doctor/dashboard", status_code=303)
    except Exception as e:
        return templates.TemplateResponse(
            "doctor/create_report.html",
            {
                "request": request,
                "user": user,
                "patient_id": patient_id,
                "patient_name": patient_name,
                "error": f"Error creating report: {str(e)}"
            }
        )


# View All Doctor Reports
@app.get("/doctor/reports", response_class=HTMLResponse)
async def doctor_reports(request: Request):
    """View all reports created by doctor"""
    user = request.session.get("user")
    if not user or user.get("role") != "doctor":
        return RedirectResponse(url="/login", status_code=303)
    
    from app.services.report_service import get_reports_by_doctor
    
    # Fetch all reports created by this doctor
    reports_raw = get_reports_by_doctor(user["id"])
    
    # Convert to dicts - use patient_name stored in report (what doctor entered)
    reports = []
    for report in reports_raw:
        # Use patient_name from report itself (what doctor entered in form)
        # This ensures doctor sees exactly what they typed
        report_dict = {
            "id": report.id,
            "patient_id": report.patient_id,
            "patient_name": report.patient_name,  # Use stored name from report
            "hospital_name": report.hospital_name,
            "diagnosis": report.diagnosis,
            "prescription": report.prescription,
            "created_at": report.created_at.strftime("%Y-%m-%d") if hasattr(report.created_at, 'strftime') else str(report.created_at),
            "notes": getattr(report, "notes", None)
        }
        reports.append(report_dict)
    
    # Sort by created_at descending (newest first)
    reports.sort(key=lambda x: x["created_at"], reverse=True)
    
    return templates.TemplateResponse(
        "doctor/reports.html",
        {
            "request": request,
            "user": user,
            "reports": reports
        }
    )


# View Single Doctor Report
@app.get("/doctor/report/{report_id}", response_class=HTMLResponse)
async def doctor_view_report(request: Request, report_id: str):
    """View a specific report created by doctor"""
    user = request.session.get("user")
    if not user or user.get("role") != "doctor":
        return RedirectResponse(url="/login", status_code=303)
    
    from app.services.report_service import get_report_by_id
    
    report = get_report_by_id(report_id)
    
    if not report or report.doctor_id != user["id"]:
        return templates.TemplateResponse(
            "notfound.html",
            {"request": request, "message": "Report not found"}
        )
    
    # Use patient_name stored in report (what doctor entered in form)
    report_dict = {
        "id": report.id,
        "patient_id": report.patient_id,
        "patient_name": report.patient_name,  # Use stored name from report
        "doctor_id": report.doctor_id,
        "hospital_name": report.hospital_name,
        "diagnosis": report.diagnosis,
        "prescription": report.prescription,
        "notes": getattr(report, "notes", None),
        "created_at": report.created_at.strftime("%Y-%m-%d") if hasattr(report.created_at, 'strftime') else str(report.created_at),
        "letterhead": getattr(report, "letterhead", None)
    }
    
    return templates.TemplateResponse(
        "doctor/view_report.html",
        {
            "request": request,
            "user": user,
            "report": report_dict
        }
    )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "3000")),
        reload=os.getenv("ENV", "development") == "development"
    )

