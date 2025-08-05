#!/usr/bin/env python3
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from batch_runner import get_supplier_from_filename

def test_supplier_detection():
    """Test supplier detection with various filename patterns"""
    
    test_files = [
        'Essity_Norway_AS_545186 ESSITY ORDREBEKREFTELSE.pdf',
        'Norgesplaster_AS_294353.pdf', 
        'Stryker_Norge_NUF_1070200364.pdf',
        'Essity_545186 ESSITY ORDREBEKREFTELSE.pdf'  # Simple format
    ]
    
    print("🧪 Testing supplier detection from filenames:")
    print("=" * 60)
    
    for filename in test_files:
        try:
            supplier = get_supplier_from_filename(filename)
            print(f'✅ {filename}')
            print(f'   └─ Detected supplier: {supplier}')
            print(f'   └─ Supplier folder: suppliers/{supplier}/')
            print()
        except Exception as e:
            print(f'❌ {filename}')
            print(f'   └─ Error: {e}')
            print()
    
    print("=" * 60)
    print("✅ Supplier detection test completed!")

if __name__ == "__main__":
    test_supplier_detection() 