"""
Database configuration and connection
Converted from Express database setup (MongoDB/Mongoose or MySQL)
Using in-memory storage for now - can be replaced with MongoDB (motor) or SQLAlchemy
"""
from typing import Dict, List, Optional
import json
from datetime import datetime
from app.models.user import User, Doctor, Patient
from app.models.report import MedicalReport
from app.models.appointment import Appointment


# In-memory database storage (equivalent to MongoDB collections or SQL tables)
# In production, replace with actual database connections
_db: Dict[str, List] = {
    "users": [],
    "doctors": [],
    "patients": [],
    "reports": [],
    "appointments": []
}


async def init_db():
    """Initialize database with mock data"""
    # Clear existing data
    _db["users"].clear()
    _db["doctors"].clear()
    _db["patients"].clear()
    _db["reports"].clear()
    _db["appointments"].clear()
    
    # Initialize with mock doctors
    mock_doctors = [
        Doctor(
            id="d1",
            name="Dr. Rajiv Sharma",
            email="rajiv.sharma@arogyamitra.com",
            role="doctor",
            specialization="Cardiologist",
            consultation_fee=800,
            extra_fee_for_report=50,
            hospital="Arogya City Hospital",
            profile_picture="/doctors/doctor1.jpg",
            created_at=datetime(2022, 1, 15)
        ),
        Doctor(
            id="d2",
            name="Dr. Priya Patel",
            email="priya.patel@arogyamitra.com",
            role="doctor",
            specialization="Pediatrician",
            consultation_fee=600,
            extra_fee_for_report=50,
            hospital="Child Care Center",
            profile_picture="/doctors/doctor2.jpg",
            created_at=datetime(2022, 3, 10)
        ),
        Doctor(
            id="d3",
            name="Dr. Anand Gupta",
            email="anand.gupta@arogyamitra.com",
            role="doctor",
            specialization="Neurologist",
            consultation_fee=1200,
            extra_fee_for_report=100,
            hospital="Neuro Sciences Institute",
            profile_picture="/doctors/doctor3.jpg",
            created_at=datetime(2021, 11, 5)
        )
    ]
    
    # Initialize with mock patients
    mock_patients = [
        Patient(
            id="p1",
            name="Aarav Singh",
            email="aarav@example.com",
            role="patient",
            profile_picture="/patients/patient1.jpg",
            created_at=datetime(2022, 5, 20)
        ),
        Patient(
            id="p2",
            name="Meera Desai",
            email="meera@example.com",
            role="patient",
            profile_picture="/patients/patient2.jpg",
            created_at=datetime(2022, 7, 12)
        )
    ]
    
    _db["doctors"].extend(mock_doctors)
    _db["patients"].extend(mock_patients)
    _db["users"].extend([*mock_doctors, *mock_patients])
    
    # Initialize with mock reports
    mock_reports = [
        MedicalReport(
            id="r1",
            patient_id="p1",
            patient_name="Aarav Singh",  # Patient name from mock_patients
            doctor_id="d1",
            hospital_name="Arogya City Hospital",
            diagnosis="Hypertension Stage 1",
            prescription="Amlodipine 5mg once daily, low sodium diet",
            notes="Follow up in 2 weeks. Monitor BP daily.",
            created_at=datetime(2023, 1, 10),
            letterhead={
                "hospital_name": "Arogya City Hospital",
                "address": "123 Health Avenue, Mumbai, 400001",
                "contact_info": "Tel: +91 22 12345678, Email: info@arogyacityhospital.com"
            }
        ),
        MedicalReport(
            id="r2",
            patient_id="p1",
            patient_name="Aarav Singh",  # Patient name from mock_patients
            doctor_id="d3",
            hospital_name="Neuro Sciences Institute",
            diagnosis="Tension headache",
            prescription="Ibuprofen 400mg as needed, stress management techniques",
            notes="MRI scan negative for pathological findings.",
            created_at=datetime(2023, 2, 15),
            letterhead={
                "hospital_name": "Neuro Sciences Institute",
                "address": "45 Brain Street, Delhi, 110001",
                "contact_info": "Tel: +91 11 87654321, Email: info@neuroinstitute.com"
            }
        )
    ]
    
    _db["reports"].extend(mock_reports)
    
    # Initialize with mock appointments
    mock_appointments = [
        Appointment(
            id="a1",
            patient_id="p1",
            doctor_id="d1",
            date=datetime(2023, 5, 25, 10, 30, 0),
            status="completed",
            total_fee=850
        ),
        Appointment(
            id="a2",
            patient_id="p2",
            doctor_id="d2",
            date=datetime(2023, 5, 30, 15, 0, 0),
            status="scheduled",
            total_fee=650,
            qr_code="qr-code-data-string",
            qr_expiry_time=datetime.fromtimestamp(datetime.now().timestamp() + 10 * 60)
        )
    ]
    
    _db["appointments"].extend(mock_appointments)


def get_collection(collection_name: str) -> List:
    """Get a collection from the database"""
    return _db.get(collection_name, [])


def get_user_by_email(email: str) -> Optional[User]:
    """Get user by email - equivalent to MongoDB findOne"""
    users = _db["users"]
    for user in users:
        if user.email == email:
            return user
    return None


def get_user_by_id(user_id: str) -> Optional[User]:
    """Get user by ID"""
    users = _db["users"]
    for user in users:
        if user.id == user_id:
            return user
    return None

