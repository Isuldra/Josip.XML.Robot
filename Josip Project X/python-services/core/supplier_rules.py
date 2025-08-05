#!/usr/bin/env python3
"""
Supplier Rules System
Defines rules for identifying suppliers and mapping them to processing scripts.
Used by Outlook monitoring system and batch processing.
"""

import os
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class SupplierType(Enum):
    """Types of suppliers we support"""
    ESSITY = "essity"
    NORGESPLASTER = "norgesplaster"
    STRYKER = "stryker"

@dataclass
class SupplierRule:
    """Rule for identifying a supplier"""
    supplier: str
    patterns: List[str]  # Regex patterns to match
    email_domains: List[str]  # Email domains
    keywords: List[str]  # Keywords in email subject/content
    filename_patterns: List[str]  # Filename patterns
    priority: int = 1  # Higher priority = checked first

class SupplierRulesEngine:
    """Engine for identifying suppliers based on various rules"""
    
    def __init__(self):
        self.rules = self._initialize_rules()
    
    def _initialize_rules(self) -> List[SupplierRule]:
        """Initialize supplier identification rules"""
        return [
            # Essity rules
            SupplierRule(
                supplier="essity",
                patterns=[
                    r"essity",
                    r"essity.*norway",
                    r"essity.*as",
                    r"ordrebekreftelse.*essity"
                ],
                email_domains=[
                    "@essity.com",
                    "@essity.no",
                    "@essity.se"
                ],
                keywords=[
                    "essity",
                    "ordrebekreftelse",
                    "order confirmation",
                    "essity norway"
                ],
                filename_patterns=[
                    "essity_*.pdf",
                    "*essity*ordrebekreftelse*.pdf",
                    "essity*norway*as*.pdf"
                ],
                priority=1
            ),
            
            # Norgesplaster rules
            SupplierRule(
                supplier="norgesplaster",
                patterns=[
                    r"norgesplaster",
                    r"norgesplaster.*as",
                    r"norgesplaster.*nuf"
                ],
                email_domains=[
                    "@norgesplaster.no",
                    "@norgesplaster.com"
                ],
                keywords=[
                    "norgesplaster",
                    "norges plaster",
                    "norgesplaster as"
                ],
                filename_patterns=[
                    "norgesplaster_*.pdf",
                    "*norgesplaster*as*.pdf"
                ],
                priority=1
            ),
            
            # Stryker rules
            SupplierRule(
                supplier="stryker",
                patterns=[
                    r"stryker",
                    r"stryker.*norge",
                    r"stryker.*nuf",
                    r"stryker.*norway"
                ],
                email_domains=[
                    "@stryker.com",
                    "@stryker.no",
                    "@stryker.se"
                ],
                keywords=[
                    "stryker",
                    "stryker norge",
                    "stryker norway",
                    "stryker nuf"
                ],
                filename_patterns=[
                    "stryker_*.pdf",
                    "*stryker*norge*.pdf",
                    "*stryker*nuf*.pdf"
                ],
                priority=1
            )
        ]
    
    def identify_supplier_from_email(self, sender_email: str, subject: str, content: str) -> Optional[str]:
        """
        Identify supplier from email information
        
        Args:
            sender_email: Email address of sender
            subject: Email subject
            content: Email content
            
        Returns:
            Supplier name or None if not identified
        """
        # Check email domains first
        for rule in sorted(self.rules, key=lambda x: x.priority, reverse=True):
            for domain in rule.email_domains:
                if domain.lower() in sender_email.lower():
                    return rule.supplier
        
        # Check subject and content for keywords
        combined_text = f"{subject} {content}".lower()
        
        for rule in sorted(self.rules, key=lambda x: x.priority, reverse=True):
            # Check patterns
            for pattern in rule.patterns:
                if re.search(pattern, combined_text, re.IGNORECASE):
                    return rule.supplier
            
            # Check keywords
            for keyword in rule.keywords:
                if keyword.lower() in combined_text:
                    return rule.supplier
        
        return None
    
    def identify_supplier_from_filename(self, filename: str) -> Optional[str]:
        """
        Identify supplier from filename
        
        Args:
            filename: Name of the file
            
        Returns:
            Supplier name or None if not identified
        """
        filename_lower = filename.lower()
        
        for rule in sorted(self.rules, key=lambda x: x.priority, reverse=True):
            # Check filename patterns
            for pattern in rule.filename_patterns:
                # Convert pattern to regex
                regex_pattern = pattern.replace("*", ".*").replace("?", ".")
                if re.match(regex_pattern, filename_lower):
                    return rule.supplier
            
            # Check patterns
            for pattern in rule.patterns:
                if re.search(pattern, filename_lower):
                    return rule.supplier
        
        return None
    
    def get_supplier_info(self, supplier: str) -> Dict[str, any]:
        """
        Get information about a supplier
        
        Args:
            supplier: Supplier name
            
        Returns:
            Dictionary with supplier information
        """
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        suppliers_dir = os.path.join(base_dir, "suppliers")
        supplier_dir = os.path.join(suppliers_dir, supplier)
        
        if not os.path.exists(supplier_dir):
            raise ValueError(f"Supplier directory not found: {supplier_dir}")
        
        # Check for required files
        batch_file = os.path.join(supplier_dir, f"batch_generate_{supplier}.py")
        parser_file = os.path.join(supplier_dir, f"{supplier}.py")
        
        return {
            "name": supplier,
            "directory": supplier_dir,
            "batch_script": batch_file if os.path.exists(batch_file) else None,
            "parser_script": parser_file if os.path.exists(parser_file) else None,
            "has_batch_script": os.path.exists(batch_file),
            "has_parser_script": os.path.exists(parser_file)
        }
    
    def get_all_suppliers(self) -> List[Dict[str, any]]:
        """
        Get information about all available suppliers
        
        Returns:
            List of supplier information dictionaries
        """
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        suppliers_dir = os.path.join(base_dir, "suppliers")
        
        suppliers = []
        for item in os.listdir(suppliers_dir):
            item_path = os.path.join(suppliers_dir, item)
            if os.path.isdir(item_path) and item != "__pycache__":
                try:
                    supplier_info = self.get_supplier_info(item)
                    suppliers.append(supplier_info)
                except Exception as e:
                    print(f"Warning: Could not get info for supplier {item}: {e}")
        
        return suppliers
    
    def validate_supplier(self, supplier: str) -> bool:
        """
        Validate that a supplier exists and has required scripts
        
        Args:
            supplier: Supplier name to validate
            
        Returns:
            True if supplier is valid, False otherwise
        """
        try:
            info = self.get_supplier_info(supplier)
            return info["has_batch_script"] and info["has_parser_script"]
        except:
            return False

# Global instance
rules_engine = SupplierRulesEngine()

def identify_supplier(email_info: Dict[str, str] = None, filename: str = None) -> Optional[str]:
    """
    Identify supplier from email information and/or filename
    
    Args:
        email_info: Dictionary with 'sender_email', 'subject', 'content'
        filename: Name of the file
        
    Returns:
        Supplier name or None if not identified
    """
    supplier = None
    
    # Try to identify from email first
    if email_info:
        supplier = rules_engine.identify_supplier_from_email(
            email_info.get('sender_email', ''),
            email_info.get('subject', ''),
            email_info.get('content', '')
        )
    
    # If not found from email, try filename
    if not supplier and filename:
        supplier = rules_engine.identify_supplier_from_filename(filename)
    
    # Validate the supplier
    if supplier and rules_engine.validate_supplier(supplier):
        return supplier
    
    return None

def get_supplier_processing_info(supplier: str) -> Dict[str, any]:
    """
    Get processing information for a supplier
    
    Args:
        supplier: Supplier name
        
    Returns:
        Dictionary with processing information
    """
    return rules_engine.get_supplier_info(supplier)

if __name__ == "__main__":
    # Test the rules engine
    print("🧪 Testing Supplier Rules Engine")
    print("=" * 50)
    
    # Test email identification
    test_emails = [
        {
            "sender_email": "orders@essity.no",
            "subject": "Order Confirmation 545186",
            "content": "Please find attached order confirmation from Essity Norway AS"
        },
        {
            "sender_email": "info@norgesplaster.no",
            "subject": "Norgesplaster AS - Order 294353",
            "content": "Order confirmation from Norgesplaster AS"
        },
        {
            "sender_email": "stryker@stryker.com",
            "subject": "Stryker Norge NUF Order",
            "content": "Order from Stryker Norge NUF"
        }
    ]
    
    print("📧 Testing email identification:")
    for i, email in enumerate(test_emails, 1):
        supplier = identify_supplier(email_info=email)
        print(f"  {i}. {email['sender_email']} -> {supplier or 'Not identified'}")
    
    print("\n📁 Testing filename identification:")
    test_files = [
        "Essity_Norway_AS_545186 ESSITY ORDREBEKREFTELSE.pdf",
        "Norgesplaster_AS_294353.pdf",
        "Stryker_Norge_NUF_1070200364.pdf"
    ]
    
    for filename in test_files:
        supplier = identify_supplier(filename=filename)
        print(f"  {filename} -> {supplier or 'Not identified'}")
    
    print("\n📋 Available suppliers:")
    suppliers = rules_engine.get_all_suppliers()
    for supplier in suppliers:
        status = "✅" if supplier["has_batch_script"] and supplier["has_parser_script"] else "❌"
        print(f"  {status} {supplier['name']}")
        print(f"     Batch script: {'✅' if supplier['has_batch_script'] else '❌'}")
        print(f"     Parser script: {'✅' if supplier['has_parser_script'] else '❌'}") 