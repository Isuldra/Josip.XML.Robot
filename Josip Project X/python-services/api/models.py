from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class SupplierType(str, Enum):
    ESSITY = "essity"
    NORGESPLASTER = "norgesplaster"
    STRYKER = "stryker"

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ProcessingRequest(BaseModel):
    supplier: SupplierType
    file_path: Optional[str] = None
    batch_directory: Optional[str] = None
    output_format: str = "xml"
    options: Optional[Dict[str, Any]] = None

class ProcessingResponse(BaseModel):
    id: str
    status: ProcessingStatus
    supplier: SupplierType
    input_file: Optional[str] = None
    output_file: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    processing_time: Optional[float] = None

class SupplierInfo(BaseModel):
    name: str
    type: SupplierType
    description: str
    supported_formats: List[str]
    output_formats: List[str]
    is_active: bool = True

class BatchProcessingRequest(BaseModel):
    supplier: SupplierType
    input_directory: str
    output_directory: Optional[str] = None
    options: Optional[Dict[str, Any]] = None

class BatchProcessingResponse(BaseModel):
    batch_id: str
    total_files: int
    processed_files: int
    failed_files: int
    status: ProcessingStatus
    results: List[ProcessingResponse]
    created_at: datetime
    completed_at: Optional[datetime] = None

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str
    python_version: str
    available_suppliers: List[str]
    disk_space: Optional[Dict[str, Any]] = None 