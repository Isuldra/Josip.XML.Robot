#!/usr/bin/env python3
"""
Comprehensive batch processing script for supplier PDF files.
Automatically detects supplier from filename and processes using the correct supplier folder.
"""

import os
import sys
import time
from typing import Dict, List, Any

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from batch_runner import process_single_document, get_supplier_from_filename

def process_directory(input_dir: str, output_format: str = "xml") -> Dict[str, Any]:
    """
    Process all PDF files in a directory and provide detailed feedback.
    
    Args:
        input_dir: Directory containing PDF files to process
        output_format: Output format (xml, json, etc.)
    
    Returns:
        Dictionary with processing results and statistics
    """
    print(f"🚀 Starting batch processing of directory: {input_dir}")
    print("=" * 80)
    
    if not os.path.exists(input_dir):
        raise FileNotFoundError(f"Input directory not found: {input_dir}")
    
    # Get all PDF files
    pdf_files = [f for f in os.listdir(input_dir) if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print("❌ No PDF files found in directory")
        return {
            "status": "no_files",
            "message": "No PDF files found in directory"
        }
    
    print(f"📁 Found {len(pdf_files)} PDF files to process")
    print()
    
    # Track results by supplier
    supplier_stats = {}
    processing_results = []
    
    start_time = time.time()
    
    for i, filename in enumerate(pdf_files, 1):
        file_path = os.path.join(input_dir, filename)
        
        print(f"📄 [{i}/{len(pdf_files)}] Processing: {filename}")
        
        try:
            # Detect supplier from filename
            supplier = get_supplier_from_filename(filename)
            print(f"   🏭 Detected supplier: {supplier}")
            print(f"   📁 Using folder: suppliers/{supplier}/")
            
            # Process the file
            result = process_single_document(file_path, None, output_format)
            
            # Track statistics
            if supplier not in supplier_stats:
                supplier_stats[supplier] = {
                    "total": 0,
                    "success": 0,
                    "failed": 0
                }
            
            supplier_stats[supplier]["total"] += 1
            
            if result["status"] == "completed":
                supplier_stats[supplier]["success"] += 1
                print(f"   ✅ Success: {result['output_file']}")
            else:
                supplier_stats[supplier]["failed"] += 1
                print(f"   ❌ Failed: {result.get('error', 'Unknown error')}")
            
            processing_results.append(result)
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
            processing_results.append({
                "status": "failed",
                "error": str(e),
                "input_file": filename
            })
        
        print()
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    # Print summary
    print("=" * 80)
    print("📊 BATCH PROCESSING SUMMARY")
    print("=" * 80)
    
    total_files = len(pdf_files)
    successful_files = sum(1 for r in processing_results if r.get("status") == "completed")
    failed_files = total_files - successful_files
    
    print(f"📁 Total files processed: {total_files}")
    print(f"✅ Successful: {successful_files}")
    print(f"❌ Failed: {failed_files}")
    print(f"⏱️  Processing time: {processing_time:.2f} seconds")
    print()
    
    print("🏭 Results by supplier:")
    for supplier, stats in supplier_stats.items():
        success_rate = (stats["success"] / stats["total"]) * 100 if stats["total"] > 0 else 0
        print(f"   {supplier}: {stats['success']}/{stats['total']} ({success_rate:.1f}%)")
    
    print()
    print("📋 Detailed results:")
    for result in processing_results:
        status_icon = "✅" if result.get("status") == "completed" else "❌"
        supplier = result.get("supplier", "unknown")
        filename = result.get("input_file", "unknown")
        print(f"   {status_icon} {filename} ({supplier})")
    
    return {
        "status": "completed",
        "total_files": total_files,
        "successful_files": successful_files,
        "failed_files": failed_files,
        "processing_time": processing_time,
        "supplier_stats": supplier_stats,
        "results": processing_results
    }

def main():
    """Main function for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Batch process PDF files for suppliers")
    parser.add_argument("input_dir", help="Directory containing PDF files to process")
    parser.add_argument("--output-format", default="xml", help="Output format (default: xml)")
    
    args = parser.parse_args()
    
    try:
        result = process_directory(args.input_dir, args.output_format)
        print("\n🎉 Batch processing completed!")
        
        if result["status"] == "completed":
            exit(0)
        else:
            exit(1)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        exit(1)

if __name__ == "__main__":
    main() 