"""
PII Detection and Anonymization
"""
import pandas as pd
import re
from typing import List, Dict, Any, Tuple
from app.utils import logger


class PIIFilter:
    """Detect and anonymize Personally Identifiable Information."""
    
    # PII patterns
    PII_PATTERNS = {
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        "phone": r'\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b',
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        "credit_card": r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
        "ip_address": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        "date_of_birth": r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b',
        "zip_code": r'\b\d{5}(?:-\d{4})?\b',
    }
    
    # Column name hints for PII
    PII_COLUMN_HINTS = {
        "email": ["email", "mail", "e-mail"],
        "phone": ["phone", "tel", "mobile", "cell"],
        "ssn": ["ssn", "social", "social_security"],
        "credit_card": ["credit", "card", "visa", "mastercard", "amex"],
        "name": ["name", "fname", "lname", "first", "last"],
        "address": ["address", "street", "city", "state", "zip"],
        "ip_address": ["ip", "ip_address"],
        "date_of_birth": ["dob", "birth", "birthday", "birthdate"],
    }
    
    def detect_pii_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Detect columns that likely contain PII.
        
        Returns:
            Dictionary mapping column names to detected PII types
        """
        pii_columns = {}
        
        for col in df.columns:
            col_lower = col.lower()
            
            # Check column name hints
            for pii_type, hints in self.PII_COLUMN_HINTS.items():
                if any(hint in col_lower for hint in hints):
                    pii_columns[col] = pii_type
                    logger.debug(f"Detected PII column by name: {col} -> {pii_type}")
                    break
            
            # Check data patterns if not detected by name
            if col not in pii_columns:
                sample_values = df[col].dropna().head(100).astype(str)
                for value in sample_values:
                    for pii_type, pattern in self.PII_PATTERNS.items():
                        if re.search(pattern, str(value)):
                            pii_columns[col] = pii_type
                            logger.debug(f"Detected PII column by pattern: {col} -> {pii_type}")
                            break
                    if col in pii_columns:
                        break
        
        return pii_columns
    
    def anonymize(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
        method: str = "mask",
    ) -> Tuple[pd.DataFrame, List[str]]:
        """
        Anonymize PII columns.
        
        Args:
            df: Input DataFrame
            columns: Specific columns to anonymize (None = auto-detect)
            method: 'mask', 'hash', 'redact', 'shuffle'
            
        Returns:
            Tuple of (anonymized DataFrame, list of anonymized columns)
        """
        result_df = df.copy()
        
        if columns is None:
            pii_columns = self.detect_pii_columns(df)
            columns = list(pii_columns.keys())
        
        anonymized = []
        
        for col in columns:
            if col not in result_df.columns:
                continue
            
            if method == "mask":
                result_df[col] = "******"
            elif method == "hash":
                result_df[col] = result_df[col].apply(lambda x: hash(str(x)) % 1000000)
            elif method == "redact":
                result_df[col] = "[REDACTED]"
            elif method == "shuffle":
                result_df[col] = result_df[col].sample(frac=1, random_state=42).values
            elif method == "partial_mask":
                # Show first and last character
                result_df[col] = result_df[col].astype(str).apply(
                    lambda x: x[0] + "******" + x[-1] if len(x) > 2 else "******"
                )
            
            anonymized.append(col)
            logger.info(f"Anonymized column: {col} using method: {method}")
        
        return result_df, anonymized
    
    def get_pii_report(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate a PII detection report.
        
        Returns:
            Dictionary with PII detection results
        """
        pii_columns = self.detect_pii_columns(df)
        
        report = {
            "total_columns": len(df.columns),
            "pii_columns_detected": len(pii_columns),
            "pii_columns": pii_columns,
            "risk_level": "high" if len(pii_columns) > 3 else "medium" if len(pii_columns) > 0 else "low",
            "recommendations": [],
        }
        
        if pii_columns:
            report["recommendations"].append(f"Anonymize {len(pii_columns)} PII columns before sharing")
            report["recommendations"].append("Consider using hash or shuffle method for data utility")
        
        return report
