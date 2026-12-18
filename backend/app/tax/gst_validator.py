import re
from typing import Dict, Any

class GSTValidator:
    """
    GSTIN (Goods and Services Tax Identification Number) Format Validator.
    Performs standard 15-character GSTIN structure validation for Indian Tax Compliance.
    """

    # Standard 15-digit GSTIN Regex Pattern
    GSTIN_PATTERN = re.compile(r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$')

    @classmethod
    def validate_gst(cls, gst_number: str = None) -> Dict[str, Any]:
        """
        Validates GST Number format against standard GSTIN structure.

        Returns:
            {
                "gst_number": str or None,
                "status": "Valid Format" | "Invalid Format" | "Missing GST" | "Needs Verification",
                "is_valid": bool,
                "reason": str
            }
        """
        if not gst_number or not str(gst_number).strip() or str(gst_number).strip().lower() in ('none', 'null', 'n/a', 'nan', 'not found', 'not detected', 'missing'):
            return {
                "gst_number": None,
                "status": "Missing GST",
                "is_valid": False,
                "reason": "GSTIN is missing or not provided in the extracted document."
            }

        cleaned_gst = str(gst_number).strip().upper()
        # Remove common spaces or hyphens introduced during OCR
        cleaned_gst_no_spaces = re.sub(r'[\s\-]', '', cleaned_gst)

        if not cleaned_gst_no_spaces:
            return {
                "gst_number": None,
                "status": "Missing GST",
                "is_valid": False,
                "reason": "GSTIN field is empty."
            }

        # Check exact pattern match
        if cls.GSTIN_PATTERN.match(cleaned_gst_no_spaces):
            state_code = cleaned_gst_no_spaces[:2]
            pan = cleaned_gst_no_spaces[2:12]
            return {
                "gst_number": cleaned_gst_no_spaces,
                "status": "Valid Format",
                "is_valid": True,
                "reason": f"Valid GSTIN structure (State Code: {state_code}, PAN: {pan})."
            }

        # Handle edge cases: Length is 15 but has character anomalies
        if len(cleaned_gst_no_spaces) == 15:
            # Check if reason is state code or PAN section
            if not cleaned_gst_no_spaces[:2].isdigit():
                reason = "Invalid State Code prefix (must start with 2 digits)."
            elif not re.match(r'^[A-Z]{5}[0-9]{4}[A-Z]{1}$', cleaned_gst_no_spaces[2:12]):
                reason = "Invalid embedded PAN structure within GSTIN."
            elif cleaned_gst_no_spaces[13] != 'Z':
                reason = "14th character of GSTIN must be 'Z'."
            else:
                reason = "GSTIN format violates standard checksum or structure rules."

            return {
                "gst_number": cleaned_gst_no_spaces,
                "status": "Invalid Format",
                "is_valid": False,
                "reason": reason
            }

        # Handle partial OCR or length discrepancy
        if 12 <= len(cleaned_gst_no_spaces) <= 16:
            return {
                "gst_number": cleaned_gst_no_spaces,
                "status": "Needs Verification",
                "is_valid": False,
                "reason": f"GSTIN length ({len(cleaned_gst_no_spaces)} chars) deviates from standard 15-character format."
            }

        return {
            "gst_number": cleaned_gst_no_spaces,
            "status": "Invalid Format",
            "is_valid": False,
            "reason": f"Invalid GSTIN length ({len(cleaned_gst_no_spaces)} characters; expected 15)."
        }
