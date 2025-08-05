from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os
import shutil
import tempfile
from pathlib import Path
from typing import List, Optional
import asyncio
from datetime import datetime

from .models import ProcessingRequest, ProcessingResponse, SupplierInfo
from .routes import processing, suppliers, health

app = FastAPI(
    title="Josip Project X - Document Processing API",
    description="API for processing supplier documents and generating XML files",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(processing.router, prefix="/process", tags=["processing"])
app.include_router(suppliers.router, prefix="/suppliers", tags=["suppliers"])

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Josip Project X - Document Processing API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "endpoints": {
            "health": "/health",
            "process": "/process",
            "suppliers": "/suppliers"
        }
    }

@app.get("/docs")
async def api_docs():
    """Redirect to API documentation"""
    return {"message": "API documentation available at /docs"}

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 