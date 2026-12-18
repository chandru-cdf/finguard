from typing import Dict, Any
from app.tax.gst_validator import GSTValidator
from app.tax.tax_calculator import TaxCalculator

class TaxComplianceChecker:
    """
    Tax Compliance & GST Validation Checker Engine (Phase 7).
    Evaluates Extracted Invoice OCR Data and determines overall compliance result:
    - COMPLIANT
    - NON-COMPLIANT
    - NEEDS REVIEW
    """

    @classmethod
    def evaluate_compliance(cls, ocr_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes OCR Extracted Data dictionary and evaluates GST & Tax compliance.

        Returns structured compliance payload matching DB schema.
        """
        gst_number = ocr_data.get('gst_number')
        invoice_number = ocr_data.get('invoice_number')
        invoice_date = ocr_data.get('invoice_date')

        taxable_amount = ocr_data.get('taxable_amount')
        cgst = ocr_data.get('cgst')
        sgst = ocr_data.get('sgst')
        igst = ocr_data.get('igst')
        total_tax = ocr_data.get('total_tax')
        invoice_total = ocr_data.get('total_amount') or ocr_data.get('invoice_total')

        # Step 1: Run GST Validation
        gst_res = GSTValidator.validate_gst(gst_number)
        gst_status = gst_res['status']  # "Valid Format", "Invalid Format", "Missing GST", "Needs Verification"

        # Step 2: Run Tax Calculation Verification
        tax_res = TaxCalculator.verify_tax_calculations(
            taxable_amount=taxable_amount,
            cgst=cgst,
            sgst=sgst,
            igst=igst,
            total_tax=total_tax,
            invoice_total=invoice_total
        )
        tax_calc_status = tax_res['tax_calculation_status']  # "Correct", "Incorrect", "Missing Amounts"

        # Step 3: Determine Compliance Result according to specification logic:
        # - Valid GST + Correct Tax Calculation -> COMPLIANT
        # - Invalid GST Format -> NON-COMPLIANT
        # - Missing GST -> NEEDS REVIEW
        # - Incorrect Tax Calculation -> NON-COMPLIANT
        # - Missing amounts or invoice date/number -> NEEDS REVIEW

        reasons = []

        if gst_status == 'Invalid Format':
            compliance_status = 'NON-COMPLIANT'
            reasons.append(f"Invalid GSTIN Format: {gst_res['reason']}")
        elif tax_calc_status == 'Incorrect':
            compliance_status = 'NON-COMPLIANT'
            reasons.append(f"Tax Calculation Mismatch: {tax_res['reason']}")
        elif gst_status == 'Missing GST':
            compliance_status = 'NEEDS REVIEW'
            reasons.append("GSTIN is missing on document.")
            if tax_calc_status == 'Correct':
                reasons.append("Tax calculations match, but GST validation requires manual review.")
        elif gst_status == 'Needs Verification':
            compliance_status = 'NEEDS REVIEW'
            reasons.append(f"GSTIN Format Alert: {gst_res['reason']}")
        elif tax_calc_status == 'Missing Amounts':
            compliance_status = 'NEEDS REVIEW'
            reasons.append("Tax calculations could not be fully verified due to missing monetary fields.")
        elif gst_status == 'Valid Format' and tax_calc_status == 'Correct':
            compliance_status = 'COMPLIANT'
            reasons.append("Valid GSTIN format and correct tax calculation match.")
        else:
            compliance_status = 'NEEDS REVIEW'
            reasons.append("Document requires auditor verification.")

        # Additional metadata warnings
        if not invoice_number:
            reasons.append("Invoice number is missing.")
        if not invoice_date:
            reasons.append("Invoice date is missing.")

        return {
            "gst_number": gst_res['gst_number'],
            "gst_status": gst_status,
            "taxable_amount": taxable_amount,
            "cgst": cgst,
            "sgst": sgst,
            "igst": igst,
            "total_tax": total_tax,
            "invoice_total": invoice_total,
            "tax_calculation_status": tax_calc_status,
            "compliance_status": compliance_status,
            "compliance_reason": " | ".join(reasons),
            "gst_details": gst_res,
            "tax_details": tax_res
        }
