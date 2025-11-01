"""
Medical Report models
Converted from Express models/types for MedicalReport
"""
from typing import Optional, List, Dict
from datetime import datetime
from pydantic import BaseModel


class Letterhead(BaseModel):
    """Letterhead model"""
    hospital_name: str
    logo: Optional[str] = None
    address: str
    contact_info: str
    footer: Optional[str] = None


class MedicalReportBase(BaseModel):
    """Base medical report model"""
    id: str
    patient_id: str
    patient_name: str  # Store patient name from form
    doctor_id: str
    hospital_name: str
    diagnosis: str
    prescription: str
    notes: Optional[str] = None
    images: Optional[List[str]] = None
    created_at: datetime
    letterhead: Optional[Dict] = None


class MedicalReport(MedicalReportBase):
    """Medical Report model"""
    model_config = {"extra": "allow"}  # Allow extra fields for dynamic updates


class MedicalReportCreate(BaseModel):
    """Medical report creation model"""
    patient_id: str
    patient_name: str
    hospital_name: str
    diagnosis: str
    prescription: str
    notes: Optional[str] = None
    images: Optional[List[str]] = None
    use_letterhead: bool = True


class MedicalReportResponse(BaseModel):
    """Medical report response model"""
    id: str
    patient_id: str
    doctor_id: str
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
    hospital_name: str
    diagnosis: str
    prescription: str
    notes: Optional[str] = None
    images: Optional[List[str]] = None
    created_at: datetime
    letterhead: Optional[Dict] = None

