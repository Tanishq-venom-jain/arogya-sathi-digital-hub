"""
Error handler middleware
Converted from Express error handling middleware
Note: FastAPI handles errors differently - HTTPExceptions are caught automatically
This module provides error response formatting utilities
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Validation error handler - equivalent to Express validation middleware
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "message": "Validation error",
                "details": exc.errors(),
                "statusCode": 422
            }
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    HTTP exception handler - formats HTTPExceptions consistently
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "message": exc.detail,
                "statusCode": exc.status_code
            }
        }
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Generic error handler - equivalent to Express error handling middleware
    """
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "message": str(exc) or "Internal server error",
                "statusCode": 500
            }
        }
    )
