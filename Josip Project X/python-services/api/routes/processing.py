from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
import os
import uuid
import asyncio
from datetime import datetime
from typing import List
import shutil

from ..models import ProcessingRequest, ProcessingResponse, ProcessingStatus, SupplierType
from ...core.batch_runner import process_single_document, process_batch_directory

router = APIRouter()

# In-memory storage for processing jobs (in production, use a database)
processing_jobs = {}

@router.post("/single", response_model=ProcessingResponse)
async def process_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    supplier: SupplierType = SupplierType.ESSITY,
    output_format: str = "xml"
):
    """Process a single document"""
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.pdf', '.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="Only PDF and Excel files are supported")
        
        # Create job ID
        job_id = str(uuid.uuid4())
        
        # Save uploaded file
        input_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "input")
        os.makedirs(input_dir, exist_ok=True)
        
        file_path = os.path.join(input_dir, f"{job_id}_{file.filename}")
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Create processing job
        job = ProcessingResponse(
            id=job_id,
            status=ProcessingStatus.PENDING,
            supplier=supplier,
            input_file=file.filename,
            created_at=datetime.now()
        )
        processing_jobs[job_id] = job
        
        # Start processing in background
        background_tasks.add_task(
            process_document_background,
            job_id,
            file_path,
            supplier,
            output_format
        )
        
        return job
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")

@router.post("/batch", response_model=dict)
async def process_batch(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    supplier: SupplierType = SupplierType.ESSITY,
    output_format: str = "xml"
):
    """Process multiple documents in batch"""
    try:
        batch_id = str(uuid.uuid4())
        input_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "input", batch_id)
        os.makedirs(input_dir, exist_ok=True)
        
        # Save uploaded files
        saved_files = []
        for file in files:
            if not file.filename.lower().endswith(('.pdf', '.xlsx', '.xls')):
                continue
                
            file_path = os.path.join(input_dir, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_files.append(file_path)
        
        if not saved_files:
            raise HTTPException(status_code=400, detail="No valid files provided")
        
        # Start batch processing in background
        background_tasks.add_task(
            process_batch_background,
            batch_id,
            input_dir,
            supplier,
            output_format
        )
        
        return {
            "batch_id": batch_id,
            "total_files": len(saved_files),
            "status": "processing",
            "message": f"Batch processing started for {len(saved_files)} files"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process batch: {str(e)}")

@router.get("/status/{job_id}", response_model=ProcessingResponse)
async def get_processing_status(job_id: str):
    """Get the status of a processing job"""
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return processing_jobs[job_id]

@router.get("/download/{job_id}")
async def download_result(job_id: str):
    """Download the processed result file"""
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = processing_jobs[job_id]
    if job.status != ProcessingStatus.COMPLETED or not job.output_file:
        raise HTTPException(status_code=400, detail="Job not completed or no output file")
    
    output_path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "output", job.output_file)
    if not os.path.exists(output_path):
        raise HTTPException(status_code=404, detail="Output file not found")
    
    return FileResponse(
        path=output_path,
        filename=job.output_file,
        media_type="application/xml"
    )

async def process_document_background(job_id: str, file_path: str, supplier: SupplierType, output_format: str):
    """Background task to process a single document"""
    try:
        job = processing_jobs[job_id]
        job.status = ProcessingStatus.PROCESSING
        
        # Process the document
        result = await process_single_document(file_path, supplier.value, output_format)
        
        job.status = ProcessingStatus.COMPLETED
        job.output_file = result.get("output_file")
        job.completed_at = datetime.now()
        job.processing_time = (job.completed_at - job.created_at).total_seconds()
        
    except Exception as e:
        job = processing_jobs[job_id]
        job.status = ProcessingStatus.FAILED
        job.error_message = str(e)
        job.completed_at = datetime.now()

async def process_batch_background(batch_id: str, input_dir: str, supplier: SupplierType, output_format: str):
    """Background task to process multiple documents"""
    try:
        # Process batch using the existing batch runner
        await process_batch_directory(input_dir, supplier.value, output_format)
        
    except Exception as e:
        print(f"Batch processing failed for {batch_id}: {str(e)}")

async def process_single_document(file_path: str, supplier: str, output_format: str):
    """Process a single document using the existing batch runner"""
    from ...core.batch_runner import process_single_document as process_doc
    return process_doc(file_path, supplier, output_format)

async def process_batch_directory(input_dir: str, supplier: str, output_format: str):
    """Process a directory of documents"""
    from ...core.batch_runner import process_batch_directory as process_batch
    return await process_batch(input_dir, supplier, output_format) 