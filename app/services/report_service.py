"""
Medical Report service
Converted from Express report service logic
"""
from typing import List, Optional
from datetime import datetime
import uuid
from app.config.database import get_collection, get_user_by_id
from app.models.report import MedicalReport, MedicalReportCreate


def get_reports_by_patient(patient_id: str) -> List[MedicalReport]:
    """Get all reports for a patient"""
    reports = get_collection("reports")
    return [r for r in reports if r.patient_id == patient_id]


def get_reports_by_doctor(doctor_id: str) -> List[MedicalReport]:
    """Get all reports created by a doctor"""
    reports = get_collection("reports")
    return [r for r in reports if r.doctor_id == doctor_id]


def get_report_by_id(report_id: str) -> Optional[MedicalReport]:
    """Get report by ID"""
    reports = get_collection("reports")
    for report in reports:
        if report.id == report_id:
            return report
    return None


def create_report(report_data: MedicalReportCreate, doctor_id: str) -> MedicalReport:
    """Create a new medical report"""
    # Generate letterhead if requested
    letterhead = None
    if report_data.use_letterhead:
        doctor = get_user_by_id(doctor_id)
        if doctor and hasattr(doctor, "hospital"):
            letterhead = {
                "hospital_name": report_data.hospital_name,
                "address": "123 Health Avenue, Mumbai, 400001",  # In real app, fetch from doctor profile
                "contact_info": f"Tel: +91 22 12345678, Email: info@{report_data.hospital_name.lower().replace(' ', '')}.com"
            }
    
    new_report = MedicalReport(
        id=str(uuid.uuid4()),
        patient_id=report_data.patient_id,
        patient_name=report_data.patient_name,  # Store patient name from form
        doctor_id=doctor_id,
        hospital_name=report_data.hospital_name,
        diagnosis=report_data.diagnosis,
        prescription=report_data.prescription,
        notes=report_data.notes,
        images=report_data.images,
        created_at=datetime.now(),
        letterhead=letterhead
    )
    
    # Add to database
    reports = get_collection("reports")
    reports.append(new_report)
    
    return new_report

