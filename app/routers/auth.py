"""
Authentication routes
Converted from: Express routes/auth.js (or similar auth routes file)
Original Express equivalent: router.post('/login', authController.login)
"""
from fastapi import APIRouter, HTTPException, Depends
from app.models.user import UserLogin
from app.services.auth_service import authenticate_user
from app.middleware.auth_middleware import get_current_user
from app.utils.helpers import success_response, error_response

router = APIRouter()


@router.post("/login")
async def login(login_data: UserLogin):
    """
    Login endpoint - equivalent to Express POST /api/auth/login
    """
    result = await authenticate_user(login_data)
    
    if not result:
        raise HTTPException(
            status_code=401,
            detail="Invalid email, password, or role"
        )
    
    return success_response(result, "Login successful")


@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    """
    Logout endpoint - equivalent to Express POST /api/auth/logout
    In JWT-based auth, logout is typically handled client-side by removing the token
    """
    return success_response(None, "Logged out successfully")


@router.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Get current user info - equivalent to Express GET /api/auth/me
    """
    return success_response(current_user, "User information retrieved")

