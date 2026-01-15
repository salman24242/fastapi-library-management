from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime

from ..dependencies import get_db

router = APIRouter(
    prefix="/library/api/health",
    tags=["Health"]
)


@router.get("/", response_model=dict)
async def health_check():
    """
    Basic health check endpoint
    Returns service status and version info
    """
    return {
        "status": "healthy",
        "service": "Library Management System",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/db", response_model=dict)
async def database_health_check(db: Session = Depends(get_db)):
    """
    Check database connectivity
    Returns database status
    """
    try:
        # Execute a simple query to check DB connection
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
            "message": "Database connection is working",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }


@router.get("/detailed", response_model=dict)
async def detailed_health_check(db: Session = Depends(get_db)):
    """
    Detailed health check with database statistics
    """
    try:
        from ..models import BookModel

        # Get total book count
        total_books = db.query(BookModel).count()

        return {
            "status": "healthy",
            "service": "Library Management System",
            "version": "1.0.0",
            "database": {
                "status": "connected",
                "total_books": total_books
            },
            "endpoints": {
                "books": "/library/api/books",
                "health": "/library/api/health",
                "docs": "/docs"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "degraded",
            "service": "Library Management System",
            "version": "1.0.0",
            "database": {
                "status": "error",
                "error": str(e)
            },
            "timestamp": datetime.utcnow().isoformat()
        }