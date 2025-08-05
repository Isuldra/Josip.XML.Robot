from fastapi import APIRouter, HTTPException
from ..models import HealthResponse
import sys
import os
import shutil
from datetime import datetime

router = APIRouter()

@router.get("/", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Get disk space info
        disk_usage = shutil.disk_usage(".")
        disk_space = {
            "total_gb": round(disk_usage.total / (1024**3), 2),
            "free_gb": round(disk_usage.free / (1024**3), 2),
            "used_gb": round((disk_usage.total - disk_usage.free) / (1024**3), 2)
        }
        
        # Check available suppliers
        suppliers_dir = os.path.join(os.path.dirname(__file__), "..", "..", "suppliers")
        available_suppliers = []
        if os.path.exists(suppliers_dir):
            available_suppliers = [d for d in os.listdir(suppliers_dir) 
                                if os.path.isdir(os.path.join(suppliers_dir, d)) 
                                and not d.startswith("__")]
        
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version="1.0.0",
            python_version=f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            available_suppliers=available_suppliers,
            disk_space=disk_space
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@router.get("/ping")
async def ping():
    """Simple ping endpoint"""
    return {"message": "pong", "timestamp": datetime.now().isoformat()} 