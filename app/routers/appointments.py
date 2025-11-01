"""
Appointment routes
Converted from: Express routes/appointments.js (or similar appointment routes file)
Original Express equivalent: router.get('/patient/:id', appointmentController.getPatientAppointments)
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from datetime import datetime
import uuid
from app.models.appointment import AppointmentCreate, AppointmentResponse
from app.config.database import get_collection, get_user_by_id
from app.middleware.auth_middleware import get_current_user, require_role
from app.services.qrcode_service import generate_qr_code
from app.utils.helpers import success_response

router = APIRouter()


@router.get("/patient/{patient_id}", response_model=dict)
async def get_patient_appointments(
    patient_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get appointments for a patient - equivalent to Express GET /api/appointments/patient/:id
    """
    if current_user["role"] == "patient" and current_user["id"] != patient_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    appointments = get_collection("appointments")
    patient_appointments = [a for a in appointments if a.patient_id == patient_id]
    
    # Enrich with doctor names
    appointments_data = []
    for appointment in patient_appointments:
        doctor = get_user_by_id(appointment.doctor_id)
        appointments_data.append({
            "id": appointment.id,
            "patient_id": appointment.patient_id,
            "doctor_id": appointment.doctor_id,
            "doctor_name": doctor.name if doctor else "Unknown Doctor",
            "date": appointment.date,
            "status": appointment.status,
            "total_fee": appointment.total_fee,
            "qr_code": appointment.qr_code,
            "qr_expiry_time": appointment.qr_expiry_time
        })
    
    return success_response(appointments_data, "Appointments retrieved successfully")


@router.get("/doctor/{doctor_id}", response_model=dict)
async def get_doctor_appointments(
    doctor_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get appointments for a doctor - equivalent to Express GET /api/appointments/doctor/:id
    """
    if current_user["role"] == "doctor" and current_user["id"] != doctor_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    appointments = get_collection("appointments")
    doctor_appointments = [a for a in appointments if a.doctor_id == doctor_id]
    
    # Enrich with patient names
    appointments_data = []
    for appointment in doctor_appointments:
        patient = get_user_by_id(appointment.patient_id)
        appointments_data.append({
            "id": appointment.id,
            "patient_id": appointment.patient_id,
            "patient_name": patient.name if patient else "Unknown Patient",
            "doctor_id": appointment.doctor_id,
            "date": appointment.date,
            "status": appointment.status,
            "total_fee": appointment.total_fee,
            "qr_code": appointment.qr_code,
            "qr_expiry_time": appointment.qr_expiry_time
        })
    
    return success_response(appointments_data, "Appointments retrieved successfully")


@router.get("/{appointment_id}", response_model=dict)
async def get_appointment(
    appointment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get appointment by ID - equivalent to Express GET /api/appointments/:id
    """
    appointments = get_collection("appointments")
    appointment = next((a for a in appointments if a.id == appointment_id), None)
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    # Check access
    if current_user["role"] == "patient" and appointment.patient_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user["role"] == "doctor" and appointment.doctor_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Enrich with names
    patient = get_user_by_id(appointment.patient_id)
    doctor = get_user_by_id(appointment.doctor_id)
    
    appointment_data = {
        "id": appointment.id,
        "patient_id": appointment.patient_id,
        "patient_name": patient.name if patient else "Unknown Patient",
        "doctor_id": appointment.doctor_id,
        "doctor_name": doctor.name if doctor else "Unknown Doctor",
        "date": appointment.date,
        "status": appointment.status,
        "total_fee": appointment.total_fee,
        "qr_code": appointment.qr_code,
        "qr_expiry_time": appointment.qr_expiry_time
    }
    
    return success_response(appointment_data, "Appointment retrieved successfully")


@router.post("/", response_model=dict)
async def create_appointment(
    appointment_data: AppointmentCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new appointment - equivalent to Express POST /api/appointments
    """
    # Verify patient exists
    patient = get_user_by_id(appointment_data.patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Verify doctor exists
    doctor = get_user_by_id(appointment_data.doctor_id)
    if not doctor or doctor.role != "doctor":
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Calculate total fee
    consultation_fee = getattr(doctor, "consultation_fee", 0)
    
    # Create appointment
    appointments = get_collection("appointments")
    new_appointment = {
        "id": str(uuid.uuid4()),
        "patient_id": appointment_data.patient_id,
        "doctor_id": appointment_data.doctor_id,
        "date": appointment_data.date,
        "status": "scheduled",
        "total_fee": consultation_fee
    }
    
    # Import Appointment model for proper typing
    from app.models.appointment import Appointment
    appointment_obj = Appointment(**new_appointment)
    appointments.append(appointment_obj)
    
    # Enrich with names
    appointment_response = {
        "id": appointment_obj.id,
        "patient_id": appointment_obj.patient_id,
        "patient_name": patient.name,
        "doctor_id": appointment_obj.doctor_id,
        "doctor_name": doctor.name,
        "date": appointment_obj.date,
        "status": appointment_obj.status,
        "total_fee": appointment_obj.total_fee,
        "qr_code": appointment_obj.qr_code,
        "qr_expiry_time": appointment_obj.qr_expiry_time
    }
    
    return success_response(appointment_response, "Appointment created successfully")

