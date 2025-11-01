"""
User routes
Converted from: Express routes/users.js (or similar user routes file)
Original Express equivalent: router.get('/doctors', userController.getDoctors)
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.config.database import get_collection, get_user_by_id
from app.middleware.auth_middleware import get_current_user, require_role
from app.models.user import UserResponse
from app.utils.helpers import success_response

router = APIRouter()


@router.get("/doctors", response_model=dict)
async def get_all_doctors():
    """
    Get all doctors - equivalent to Express GET /api/users/doctors
    """
    doctors = get_collection("doctors")
    doctors_data = [
        {
            "id": doc.id,
            "name": doc.name,
            "email": doc.email,
            "role": doc.role,
            "specialization": doc.specialization,
            "consultation_fee": doc.consultation_fee,
            "extra_fee_for_report": doc.extra_fee_for_report,
            "hospital": doc.hospital,
            "profile_picture": doc.profile_picture,
            "created_at": doc.created_at
        }
        for doc in doctors
    ]
    return success_response(doctors_data, "Doctors retrieved successfully")


@router.get("/doctors/{doctor_id}", response_model=dict)
async def get_doctor_by_id(doctor_id: str):
    """
    Get doctor by ID - equivalent to Express GET /api/users/doctors/:id
    """
    doctor = get_user_by_id(doctor_id)
    
    if not doctor or doctor.role != "doctor":
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    doctor_data = {
        "id": doctor.id,
        "name": doctor.name,
        "email": doctor.email,
        "role": doctor.role,
        "specialization": getattr(doctor, "specialization", None),
        "consultation_fee": getattr(doctor, "consultation_fee", None),
        "extra_fee_for_report": getattr(doctor, "extra_fee_for_report", None),
        "hospital": getattr(doctor, "hospital", None),
        "profile_picture": getattr(doctor, "profile_picture", None),
        "created_at": doctor.created_at
    }
    
    return success_response(doctor_data, "Doctor retrieved successfully")


@router.get("/patients", response_model=dict)
async def get_all_patients(current_user: dict = Depends(require_role("doctor"))):
    """
    Get all patients - equivalent to Express GET /api/users/patients
    Restricted to doctors only
    """
    patients = get_collection("patients")
    patients_data = [
        {
            "id": patient.id,
            "name": patient.name,
            "email": patient.email,
            "role": patient.role,
            "profile_picture": patient.profile_picture,
            "created_at": patient.created_at
        }
        for patient in patients
    ]
    return success_response(patients_data, "Patients retrieved successfully")


@router.get("/patients/{patient_id}", response_model=dict)
async def get_patient_by_id(
    patient_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get patient by ID - equivalent to Express GET /api/users/patients/:id
    Patients can view themselves, doctors can view any patient
    """
    patient = get_user_by_id(patient_id)
    
    if not patient or patient.role != "patient":
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # Patients can only view their own profile, doctors can view any
    if current_user["role"] == "patient" and current_user["id"] != patient_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    patient_data = {
        "id": patient.id,
        "name": patient.name,
        "email": patient.email,
        "role": patient.role,
        "profile_picture": patient.profile_picture,
        "created_at": patient.created_at
    }
    
    return success_response(patient_data, "Patient retrieved successfully")

