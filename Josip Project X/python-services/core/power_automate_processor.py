#!/usr/bin/env python3
"""
Power Automate Integration Script
This script is designed to be called from Power Automate to process supplier documents.
It automatically detects the supplier from the filename and uses the correct supplier folder.
"""

import os
import sys
import json
import argparse
from typing import Dict, Any, Optional
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from batch_runner import process_single_document
from supplier_rules import identify_supplier, get_supplier_processing_info

def process_file_for_power_automate(
    file_path: str, 
    output_format: str = "xml",
    create_supplier_folders: bool = True
) -> Dict[str, Any]:
    """
    Process a single file for Power Automate integration
    
    Args:
        file_path: Path to the PDF file to process
        output_format: Output format (xml, json, etc.)
        create_supplier_folders: Whether to create supplier-specific output folders
        
    Returns:
        Dictionary with processing results
    """
    try:
        # Validate file exists
        if not os.path.exists(file_path):
            return {
                "status": "error",
                "error": f"File not found: {file_path}",
                "timestamp": datetime.now().isoformat()
            }
        
        filename = os.path.basename(file_path)
        
        # Identify supplier from filename
        supplier = identify_supplier(filename=filename)
        
        if not supplier:
            return {
                "status": "error",
                "error": f"Could not identify supplier from filename: {filename}",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get supplier information
        supplier_info = get_supplier_processing_info(supplier)
        
        # Create supplier-specific output folder if requested
        output_dir = None
        if create_supplier_folders:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            output_dir = os.path.join(base_dir, "data", "output", supplier)
            os.makedirs(output_dir, exist_ok=True)
        
        # Process the file
        result = process_single_document(file_path, supplier, output_format)
        
        # Add additional information for Power Automate
        result.update({
            "timestamp": datetime.now().isoformat(),
            "supplier_info": {
                "name": supplier,
                "directory": supplier_info["directory"],
                "batch_script": supplier_info["batch_script"],
                "parser_script": supplier_info["parser_script"]
            },
            "input_file": filename,
            "output_directory": output_dir
        })
        
        return result
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat(),
            "input_file": os.path.basename(file_path) if 'file_path' in locals() else "unknown"
        }

def process_directory_for_power_automate(
    input_dir: str,
    output_format: str = "xml",
    create_supplier_folders: bool = True
) -> Dict[str, Any]:
    """
    Process all PDF files in a directory for Power Automate integration
    
    Args:
        input_dir: Directory containing PDF files
        output_format: Output format (xml, json, etc.)
        create_supplier_folders: Whether to create supplier-specific output folders
        
    Returns:
        Dictionary with batch processing results
    """
    try:
        if not os.path.exists(input_dir):
            return {
                "status": "error",
                "error": f"Directory not found: {input_dir}",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get all PDF files
        pdf_files = [f for f in os.listdir(input_dir) if f.lower().endswith('.pdf')]
        
        if not pdf_files:
            return {
                "status": "no_files",
                "message": "No PDF files found in directory",
                "timestamp": datetime.now().isoformat()
            }
        
        results = []
        supplier_stats = {}
        
        for filename in pdf_files:
            file_path = os.path.join(input_dir, filename)
            result = process_file_for_power_automate(file_path, output_format, create_supplier_folders)
            
            # Track statistics
            supplier = result.get("supplier_info", {}).get("name", "unknown")
            if supplier not in supplier_stats:
                supplier_stats[supplier] = {"total": 0, "success": 0, "failed": 0}
            
            supplier_stats[supplier]["total"] += 1
            if result["status"] == "completed":
                supplier_stats[supplier]["success"] += 1
            else:
                supplier_stats[supplier]["failed"] += 1
            
            results.append(result)
        
        return {
            "status": "completed",
            "total_files": len(pdf_files),
            "processed_files": len([r for r in results if r["status"] == "completed"]),
            "failed_files": len([r for r in results if r["status"] != "completed"]),
            "supplier_stats": supplier_stats,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

def main():
    """Main function for command-line usage with Power Automate"""
    parser = argparse.ArgumentParser(description="Power Automate Supplier Document Processor")
    parser.add_argument("--file", help="Single PDF file to process")
    parser.add_argument("--directory", help="Directory containing PDF files to process")
    parser.add_argument("--output-format", default="xml", help="Output format (default: xml)")
    parser.add_argument("--create-folders", action="store_true", help="Create supplier-specific output folders")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    
    args = parser.parse_args()
    
    if not args.file and not args.directory:
        print("❌ Error: Must specify either --file or --directory")
        sys.exit(1)
    
    try:
        if args.file:
            # Process single file
            result = process_file_for_power_automate(
                args.file, 
                args.output_format, 
                args.create_folders
            )
        else:
            # Process directory
            result = process_directory_for_power_automate(
                args.directory,
                args.output_format,
                args.create_folders
            )
        
        # Output results
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            # Human-readable output
            if result["status"] == "completed":
                print(f"✅ Success: {result.get('output_file', 'Processing completed')}")
                if "supplier_info" in result:
                    print(f"🏭 Supplier: {result['supplier_info']['name']}")
                    print(f"📁 Folder: {result['supplier_info']['directory']}")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
        
        # Exit with appropriate code
        sys.exit(0 if result["status"] == "completed" else 1)
        
    except Exception as e:
        error_result = {
            "status": "error",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }
        
        if args.json:
            print(json.dumps(error_result, indent=2))
        else:
            print(f"❌ Error: {e}")
        
        sys.exit(1)

if __name__ == "__main__":
    main() 