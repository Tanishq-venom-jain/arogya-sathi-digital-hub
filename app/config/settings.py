"""
Application settings and configuration
Converted from Express config files
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application settings"""
    
    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "3000"))
    ENV: str = os.getenv("ENV", "development")
    
    # CORS settings
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "http://localhost:8080").split(",")
    
    # JWT settings
    JWT_SECRET: str = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
    JWT_EXPIRATION: int = int(os.getenv("JWT_EXPIRATION", "24"))  # hours
    
    # Database settings (if using actual database)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    
    # QR Code settings
    QR_CODE_EXPIRY_MINUTES: int = int(os.getenv("QR_CODE_EXPIRY_MINUTES", "10"))


settings = Settings()

