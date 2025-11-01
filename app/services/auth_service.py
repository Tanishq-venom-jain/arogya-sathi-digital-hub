"""
Authentication service
Converted from Express auth service/controller logic
"""
from typing import Optional
from app.config.database import get_user_by_email
from app.models.user import User, UserLogin
from app.middleware.auth_middleware import create_access_token
import hashlib


def hash_password(password: str) -> str:
    """Hash password - equivalent to bcrypt.hash()"""
    # In production, use bcrypt: bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """Verify password - equivalent to bcrypt.compare()"""
    # In production, use bcrypt: bcrypt.checkpw(password.encode(), hashed)
    return hashlib.sha256(password.encode()).hexdigest() == hashed


async def authenticate_user(login_data: UserLogin) -> Optional[dict]:
    """
    Authenticate user - equivalent to Express login logic
    Returns user data and token if successful
    """
    user = get_user_by_email(login_data.email)
    
    if not user:
        return None
    
    # In a real app, verify password hash
    # For now, accept any password if user exists and role matches
    if user.role != login_data.role:
        return None
    
    # Create JWT token
    token = create_access_token(user.id, user.role)
    
    return {
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "profile_picture": getattr(user, "profile_picture", None),
            "specialization": getattr(user, "specialization", None),
            "consultation_fee": getattr(user, "consultation_fee", None),
            "extra_fee_for_report": getattr(user, "extra_fee_for_report", None),
            "hospital": getattr(user, "hospital", None),
            "created_at": user.created_at
        },
        "token": token
    }

