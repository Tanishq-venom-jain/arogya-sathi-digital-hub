"""
Appointment models
Converted from Express models/types for Appointment
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel

AppointmentStatus = str  # "scheduled" | "completed" | "cancelled"


class AppointmentBase(BaseModel):
    """Base appointment model"""
    id: str
    patient_id: str
    doctor_id: str
    date: datetime
    status: AppointmentStatus
    total_fee: float
    qr_code: Optional[str] = None
    qr_expiry_time: Optional[datetime] = None


class Appointment(AppointmentBase):
    """Appointment model"""
    model_config = {"extra": "allow"}  # Allow extra fields for dynamic updates


class AppointmentCreate(BaseModel):
    """Appointment creation model"""
    patient_id: str
    doctor_id: str
    date: datetime


class AppointmentResponse(BaseModel):
    """Appointment response model"""
    id: str
    patient_id: str
    doctor_id: str
    patient_name: Optional[str] = None
    doctor_name: Optional[str] = None
    date: datetime
    status: AppointmentStatus
    total_fee: float
    qr_code: Optional[str] = None
    qr_expiry_time: Optional[datetime] = None

