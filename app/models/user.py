"""
User models
Converted from Express models/types for User, Doctor, Patient
"""
from typing import Optional, Literal
from datetime import datetime
from pydantic import BaseModel, EmailStr


UserRole = Literal["patient", "doctor"]


class UserBase(BaseModel):
    """Base user model"""
    id: str
    name: str
    email: EmailStr
    role: UserRole
    profile_picture: Optional[str] = None
    created_at: datetime


class User(UserBase):
    """User model"""
    pass


class Patient(UserBase):
    """Patient model extending User"""
    role: Literal["patient"] = "patient"


class Doctor(UserBase):
    """Doctor model extending User"""
    role: Literal["doctor"] = "doctor"
    specialization: str
    consultation_fee: float
    extra_fee_for_report: float
    hospital: Optional[str] = None


class UserCreate(BaseModel):
    """User creation model"""
    name: str
    email: EmailStr
    password: str
    role: UserRole


class UserLogin(BaseModel):
    """User login model"""
    email: EmailStr
    password: str
    role: UserRole


class UserResponse(BaseModel):
    """User response model"""
    id: str
    name: str
    email: EmailStr
    role: UserRole
    profile_picture: Optional[str] = None
    created_at: datetime
    specialization: Optional[str] = None
    consultation_fee: Optional[float] = None
    extra_fee_for_report: Optional[float] = None
    hospital: Optional[str] = None

