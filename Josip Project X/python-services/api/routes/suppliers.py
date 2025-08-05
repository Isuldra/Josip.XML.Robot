from fastapi import APIRouter, HTTPException
from typing import List
import os

from ..models import SupplierInfo, SupplierType

router = APIRouter()

# Supplier information
SUPPLIERS = {
    SupplierType.ESSITY: SupplierInfo(
        name="Essity",
        type=SupplierType.ESSITY,
        description="Process Essity order confirmations and generate XML files",
        supported_formats=["pdf"],
        output_formats=["xml"],
        is_active=True
    ),
    SupplierType.NORGESPLASTER: SupplierInfo(
        name="Norgesplaster",
        type=SupplierType.NORGESPLASTER,
        description="Process Norgesplaster documents and generate XML files",
        supported_formats=["pdf"],
        output_formats=["xml"],
        is_active=True
    ),
    SupplierType.STRYKER: SupplierInfo(
        name="Stryker",
        type=SupplierType.STRYKER,
        description="Process Stryker medical device documents and generate XML files",
        supported_formats=["pdf"],
        output_formats=["xml"],
        is_active=True
    )
}

@router.get("/", response_model=List[SupplierInfo])
async def list_suppliers():
    """Get list of all available suppliers"""
    return list(SUPPLIERS.values())

@router.get("/{supplier_type}", response_model=SupplierInfo)
async def get_supplier(supplier_type: SupplierType):
    """Get information about a specific supplier"""
    if supplier_type not in SUPPLIERS:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    return SUPPLIERS[supplier_type]

@router.get("/{supplier_type}/status")
async def get_supplier_status(supplier_type: SupplierType):
    """Get the processing status and capabilities of a supplier"""
    if supplier_type not in SUPPLIERS:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    supplier = SUPPLIERS[supplier_type]
    
    # Check if supplier module exists
    suppliers_dir = os.path.join(os.path.dirname(__file__), "..", "..", "suppliers")
    supplier_dir = os.path.join(suppliers_dir, supplier_type.value)
    
    module_exists = os.path.exists(supplier_dir)
    batch_script_exists = os.path.exists(os.path.join(supplier_dir, f"batch_generate_{supplier_type.value}.py"))
    
    return {
        "supplier": supplier.dict(),
        "module_exists": module_exists,
        "batch_script_exists": batch_script_exists,
        "is_available": module_exists and batch_script_exists
    }

@router.get("/{supplier_type}/test")
async def test_supplier_processing(supplier_type: SupplierType):
    """Test the supplier processing with sample data"""
    try:
        # Check if supplier module exists
        suppliers_dir = os.path.join(os.path.dirname(__file__), "..", "..", "suppliers")
        supplier_dir = os.path.join(suppliers_dir, supplier_type.value)
        
        if not os.path.exists(supplier_dir):
            raise HTTPException(status_code=404, detail="Supplier module not found")
        
        batch_script = os.path.join(supplier_dir, f"batch_generate_{supplier_type.value}.py")
        if not os.path.exists(batch_script):
            raise HTTPException(status_code=404, detail="Batch processing script not found")
        
        # Check for sample data
        data_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "input")
        sample_files = []
        if os.path.exists(data_dir):
            for file in os.listdir(data_dir):
                if file.lower().endswith('.pdf') and supplier_type.value.lower() in file.lower():
                    sample_files.append(file)
        
        return {
            "supplier": supplier_type.value,
            "module_exists": True,
            "batch_script_exists": True,
            "sample_files_available": len(sample_files),
            "sample_files": sample_files,
            "test_ready": len(sample_files) > 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to test supplier: {str(e)}")

@router.post("/{supplier_type}/test-process")
async def test_supplier_processing_with_sample(supplier_type: SupplierType):
    """Test the supplier processing with available sample data"""
    try:
        # Find sample files for this supplier
        data_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "input")
        sample_files = []
        
        if os.path.exists(data_dir):
            for file in os.listdir(data_dir):
                if file.lower().endswith('.pdf') and supplier_type.value.lower() in file.lower():
                    sample_files.append(os.path.join(data_dir, file))
        
        if not sample_files:
            raise HTTPException(status_code=404, detail="No sample files found for this supplier")
        
        # Use the first sample file for testing
        test_file = sample_files[0]
        
        # Import and test the batch processing
        try:
            from ...core.batch_runner import process_single_document
            result = await process_single_document(test_file, supplier_type.value, "xml")
            
            return {
                "supplier": supplier_type.value,
                "test_file": os.path.basename(test_file),
                "result": result,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "supplier": supplier_type.value,
                "test_file": os.path.basename(test_file),
                "error": str(e),
                "status": "failed"
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to test supplier processing: {str(e)}") 