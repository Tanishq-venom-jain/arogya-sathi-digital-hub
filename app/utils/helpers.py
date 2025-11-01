"""
Helper utilities
Converted from Express utility functions
"""
from typing import Any, Dict
from datetime import datetime


def format_date(date: datetime, format_string: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format datetime to string"""
    return date.strftime(format_string)


def success_response(data: Any = None, message: str = "Success") -> Dict:
    """Create success response - equivalent to Express res.json({ success: true })"""
    response = {
        "success": True,
        "message": message
    }
    if data is not None:
        response["data"] = data
    return response


def error_response(message: str, status_code: int = 400, details: Any = None) -> Dict:
    """Create error response - equivalent to Express res.status().json()"""
    response = {
        "success": False,
        "error": {
            "message": message,
            "statusCode": status_code
        }
    }
    if details:
        response["error"]["details"] = details
    return response

