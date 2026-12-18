from datetime import datetime, timezone
from app import db
from app.models import Document, ExtractedData, TaxCompliance
from app.tax.compliance_checker import TaxComplianceChecker
from app.services.ocr_service import OCRService
from app.utils.errors import APIError

class TaxComplianceService:
    """
    Business Service Layer for Phase 7 Tax Compliance & GST Validation.
    Retrieves OCR Extracted data, runs compliance checks, stores TaxCompliance in DB.
    """

    @staticmethod
    def run_tax_validation(document_id: int) -> dict:
        """
        Executes Tax Compliance & GST Validation workflow on document ID.
        Reuses OCR extracted data from Phase 5 (triggers OCR automatically if missing).
        """
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document ID {document_id} not found.", status_code=404)

        # Retrieve or run OCR data
        ocr_obj = ExtractedData.query.filter_by(document_id=doc.id).first()
        if not ocr_obj:
            ocr_dict = OCRService.run_ocr_for_document(document_id)
        else:
            ocr_dict = ocr_obj.to_dict()

        # Run Compliance Checker Engine
        compliance_eval = TaxComplianceChecker.evaluate_compliance(ocr_dict)

        # Get or create TaxCompliance record in DB
        tax_comp = TaxCompliance.query.filter_by(document_id=doc.id).first()
        if not tax_comp:
            tax_comp = TaxCompliance(document_id=doc.id)
            db.session.add(tax_comp)

        # Populate DB fields
        tax_comp.gst_number = compliance_eval.get('gst_number')
        tax_comp.gst_status = compliance_eval.get('gst_status')
        tax_comp.taxable_amount = compliance_eval.get('taxable_amount')
        tax_comp.cgst = compliance_eval.get('cgst')
        tax_comp.sgst = compliance_eval.get('sgst')
        tax_comp.igst = compliance_eval.get('igst')
        tax_comp.total_tax = compliance_eval.get('total_tax')
        tax_comp.invoice_total = compliance_eval.get('invoice_total')
        tax_comp.tax_calculation_status = compliance_eval.get('tax_calculation_status')
        tax_comp.compliance_status = compliance_eval.get('compliance_status')
        tax_comp.compliance_reason = compliance_eval.get('compliance_reason')
        tax_comp.validated_at = datetime.now(timezone.utc)

        db.session.commit()
        return tax_comp.to_dict()

    @staticmethod
    def get_tax_validation(document_id: int) -> dict:
        """Retrieves existing Tax Compliance result for document ID. Runs validation on-demand if missing."""
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document ID {document_id} not found.", status_code=404)

        tax_comp = TaxCompliance.query.filter_by(document_id=doc.id).first()
        if not tax_comp:
            return TaxComplianceService.run_tax_validation(document_id)

        return tax_comp.to_dict()

    @staticmethod
    def recheck_tax_validation(document_id: int) -> dict:
        """Forces re-running tax validation check (e.g. after manual OCR corrections)."""
        return TaxComplianceService.run_tax_validation(document_id)
