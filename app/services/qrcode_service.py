"""
QR Code service
Converted from Express QR code generation/validation logic
"""
from datetime import datetime, timedelta
from typing import Dict, Optional
from app.config.settings import settings
from app.config.database import get_collection


def generate_qr_code(appointment_id: str) -> Dict[str, any]:
    """
    Generate QR code for appointment - equivalent to Express QR code generation
    """
    qr_code = f"AROGYA-{appointment_id}-{int(datetime.now().timestamp() * 1000)}"
    expiry_time = datetime.now() + timedelta(minutes=settings.QR_CODE_EXPIRY_MINUTES)
    
    return {
        "qr_code": qr_code,
        "expiry_time": expiry_time
    }


def validate_qr_code(qr_code: str) -> Optional[Dict[str, any]]:
    """
    Validate QR code - equivalent to Express QR code validation
    """
    # Extract appointment ID from QR code format: AROGYA-{appointmentId}-{timestamp}
    try:
        parts = qr_code.split("-")
        if len(parts) < 3 or parts[0] != "AROGYA":
            return None
        
        appointment_id = parts[1]
        timestamp = int(parts[2])
        
        # Check if QR code is expired (10 minutes from generation)
        generation_time = datetime.fromtimestamp(timestamp / 1000)
        expiry_time = generation_time + timedelta(minutes=settings.QR_CODE_EXPIRY_MINUTES)
        
        if datetime.now() > expiry_time:
            return None
        
        # Find appointment
        appointments = get_collection("appointments")
        for appointment in appointments:
            if appointment.id == appointment_id:
                # Check if QR code matches (use getattr for backward compatibility)
                appt_qr = getattr(appointment, "qr_code", None)
                if appt_qr == qr_code:
                    return {
                        "valid": True,
                        "appointment_id": appointment_id,
                        "expiry_time": expiry_time
                    }
        
        return None
    except (ValueError, IndexError):
        return None

