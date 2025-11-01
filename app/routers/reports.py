"""
Medical Reports routes
Converted from: Express routes/reports.js (or similar report routes file)
Original Express equivalent: router.post('/', reportController.createReport)
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from typing import List, Optional
from app.models.report import MedicalReportCreate, MedicalReportResponse
from app.services.report_service import (
    get_reports_by_patient,
    get_reports_by_doctor,
    get_report_by_id,
    create_report
)
from app.middleware.auth_middleware import get_current_user, require_role
from app.config.database import get_user_by_id
from app.utils.helpers import success_response

router = APIRouter()


@router.get("/patient/{patient_id}", response_model=dict)
async def get_patient_reports(
    patient_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get reports for a patient - equivalent to Express GET /api/reports/patient/:id
    Patients can view their own reports, doctors can view any patient's reports
    """
    if current_user["role"] == "patient" and current_user["id"] != patient_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    reports = get_reports_by_patient(patient_id)
    
    # Enrich with doctor names
    reports_data = []
    for report in reports:
        doctor = get_user_by_id(report.doctor_id)
        reports_data.append({
            "id": report.id,
            "patient_id": report.patient_id,
            "doctor_id": report.doctor_id,
            "doctor_name": doctor.name if doctor else "Unknown Doctor",
            "hospital_name": report.hospital_name,
            "diagnosis": report.diagnosis,
            "prescription": report.prescription,
            "notes": report.notes,
            "images": report.images,
            "created_at": report.created_at,
            "letterhead": report.letterhead
        })
    
    return success_response(reports_data, "Reports retrieved successfully")


@router.get("/doctor/{doctor_id}", response_model=dict)
async def get_doctor_reports(
    doctor_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get reports created by a doctor - equivalent to Express GET /api/reports/doctor/:id
    Doctors can view their own reports
    """
    if current_user["role"] == "doctor" and current_user["id"] != doctor_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    reports = get_reports_by_doctor(doctor_id)
    
    # Enrich with patient names
    reports_data = []
    for report in reports:
        patient = get_user_by_id(report.patient_id)
        reports_data.append({
            "id": report.id,
            "patient_id": report.patient_id,
            "patient_name": patient.name if patient else "Unknown Patient",
            "doctor_id": report.doctor_id,
            "hospital_name": report.hospital_name,
            "diagnosis": report.diagnosis,
            "prescription": report.prescription,
            "notes": report.notes,
            "images": report.images,
            "created_at": report.created_at,
            "letterhead": report.letterhead
        })
    
    return success_response(reports_data, "Reports retrieved successfully")


@router.get("/{report_id}", response_model=dict)
async def get_report(
    report_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get report by ID - equivalent to Express GET /api/reports/:id
    """
    report = get_report_by_id(report_id)
    
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Check access: patients can view their own reports, doctors can view their own reports
    if current_user["role"] == "patient" and report.patient_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user["role"] == "doctor" and report.doctor_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Enrich with names
    patient = get_user_by_id(report.patient_id)
    doctor = get_user_by_id(report.doctor_id)
    
    report_data = {
        "id": report.id,
        "patient_id": report.patient_id,
        "patient_name": patient.name if patient else "Unknown Patient",
        "doctor_id": report.doctor_id,
        "doctor_name": doctor.name if doctor else "Unknown Doctor",
        "hospital_name": report.hospital_name,
        "diagnosis": report.diagnosis,
        "prescription": report.prescription,
        "notes": report.notes,
        "images": report.images,
        "created_at": report.created_at,
        "letterhead": report.letterhead
    }
    
    return success_response(report_data, "Report retrieved successfully")


@router.post("/", response_model=dict)
async def create_medical_report(
    report_data: MedicalReportCreate,
    current_user: dict = Depends(require_role("doctor"))
):
    """
    Create a new medical report - equivalent to Express POST /api/reports
    Only doctors can create reports
    """
    new_report = create_report(report_data, current_user["id"])
    
    # Enrich with names
    patient = get_user_by_id(new_report.patient_id)
    doctor = get_user_by_id(new_report.doctor_id)
    
    report_response = {
        "id": new_report.id,
        "patient_id": new_report.patient_id,
        "patient_name": patient.name if patient else "Unknown Patient",
        "doctor_id": new_report.doctor_id,
        "doctor_name": doctor.name if doctor else "Unknown Doctor",
        "hospital_name": new_report.hospital_name,
        "diagnosis": new_report.diagnosis,
        "prescription": new_report.prescription,
        "notes": new_report.notes,
        "images": new_report.images,
        "created_at": new_report.created_at,
        "letterhead": new_report.letterhead
    }
    
    return success_response(report_response, "Report created successfully")

