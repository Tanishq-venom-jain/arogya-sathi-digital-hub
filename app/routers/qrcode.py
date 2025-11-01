"""
QR Code routes
Converted from: Express routes/qrcode.js (or similar QR code routes file)
Original Express equivalent: router.post('/generate', qrController.generateQRCode)
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.qrcode_service import generate_qr_code, validate_qr_code
from app.middleware.auth_middleware import get_current_user
from app.config.database import get_collection, get_user_by_id
from app.utils.helpers import success_response

router = APIRouter()


class GenerateQrRequest(BaseModel):
    """Request model for QR code generation"""
    appointment_id: str


class ValidateQrRequest(BaseModel):
    """Request model for QR code validation"""
    qr_code: str


@router.post("/generate", response_model=dict)
async def generate_appointment_qr(
    request: GenerateQrRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate QR code for an appointment - equivalent to Express POST /api/qrcode/generate
    """
    # Verify appointment exists and belongs to patient
    appointments = get_collection("appointments")
    appointment = next((a for a in appointments if a.id == request.appointment_id), None)
    
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    if current_user["role"] == "patient" and appointment.patient_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Generate QR code
    qr_data = generate_qr_code(request.appointment_id)
    
    # Update appointment with QR code
    appointment.qr_code = qr_data["qr_code"]
    appointment.qr_expiry_time = qr_data["expiry_time"]
    
    return success_response(qr_data, "QR code generated successfully")


@router.post("/validate", response_model=dict)
async def validate_appointment_qr(
    request: ValidateQrRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Validate QR code - equivalent to Express POST /api/qrcode/validate
    Doctors can validate QR codes
    """
    if current_user["role"] != "doctor":
        raise HTTPException(status_code=403, detail="Only doctors can validate QR codes")
    
    validation_result = validate_qr_code(request.qr_code)
    
    if not validation_result:
        raise HTTPException(status_code=400, detail="Invalid or expired QR code")
    
    # Get appointment details
    appointments = get_collection("appointments")
    appointment = next((a for a in appointments if a.id == validation_result["appointment_id"]), None)
    
    if appointment:
        patient = get_user_by_id(appointment.patient_id)
        validation_result["patient_id"] = appointment.patient_id
        validation_result["patient_name"] = patient.name if patient else "Unknown Patient"
    
    return success_response(validation_result, "QR code validated successfully")

