import os
import logging
from datetime import datetime, timezone
from app import db
from app.models import Document, ExtractedData
from app.ocr import TesseractOCRService, FinancialFieldExtractor
from app.utils.errors import APIError

logger = logging.getLogger(__name__)

class OCRService:
    """
    Business Logic Service for OCR Document Processing, Data Extraction,
    Database Storage, Reprocessing, and Manual Corrections.
    """

    @staticmethod
    def run_ocr_for_document(document_id: int) -> dict:
        """
        Executes complete OCR pipeline for document ID:
        Document Validation -> PDF/Image Processing -> Image Preprocessing ->
        Tesseract OCR -> Field Extraction -> DB Persistence -> Status Update.
        """
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        if not os.path.exists(doc.file_path):
            raise APIError(f"Physical document file not found at: {doc.file_path}", status_code=404)

        # Get or create ExtractedData DB row
        extracted_data_obj = ExtractedData.query.filter_by(document_id=doc.id).first()
        if not extracted_data_obj:
            extracted_data_obj = ExtractedData(document_id=doc.id)
            db.session.add(extracted_data_obj)

        extracted_data_obj.extraction_status = 'Processing'
        db.session.commit()

        # Execute OCR Service
        tesseract_svc = TesseractOCRService()
        try:
            ocr_result = tesseract_svc.process_document(doc.file_path)
        except Exception as ocr_err:
            extracted_data_obj.extraction_status = 'Failed'
            db.session.commit()
            raise APIError(f"OCR Processing Error: {str(ocr_err)}", status_code=500)

        raw_text = ocr_result.get("raw_text", "")
        confidence_score = ocr_result.get("confidence_score", 0.0)
        quality_label = ocr_result.get("quality_label", "Medium Quality")

        # Execute Field Extraction Engine
        fields = FinancialFieldExtractor.extract_fields(raw_text)

        # Populate ExtractedData record
        extracted_data_obj.raw_text = raw_text
        extracted_data_obj.confidence_score = confidence_score
        extracted_data_obj.quality_label = quality_label

        extracted_data_obj.invoice_number = fields.get("invoice_number")
        if fields.get("invoice_date"):
            try:
                extracted_data_obj.invoice_date = datetime.strptime(fields["invoice_date"], '%Y-%m-%d').date()
            except Exception:
                extracted_data_obj.invoice_date = None
        else:
            extracted_data_obj.invoice_date = None

        extracted_data_obj.company_name = fields.get("company_name")
        extracted_data_obj.vendor_name = fields.get("vendor_name")
        extracted_data_obj.customer_name = fields.get("customer_name")
        extracted_data_obj.gst_number = fields.get("gst_number")
        extracted_data_obj.pan_number = fields.get("pan_number")

        extracted_data_obj.total_amount = fields.get("total_amount")
        extracted_data_obj.taxable_amount = fields.get("taxable_amount")
        extracted_data_obj.cgst = fields.get("cgst")
        extracted_data_obj.sgst = fields.get("sgst")
        extracted_data_obj.igst = fields.get("igst")
        extracted_data_obj.total_tax = fields.get("total_tax")

        extracted_data_obj.billing_address = fields.get("billing_address")
        extracted_data_obj.shipping_address = fields.get("shipping_address")

        # Set final status
        if quality_label == "Low Quality" or confidence_score < 50.0:
            extracted_data_obj.extraction_status = 'Needs Review'
        else:
            extracted_data_obj.extraction_status = 'Completed'

        # Also update parent document status
        if doc.status == 'Pending' or doc.status == 'Processing':
            doc.status = 'Verified' if extracted_data_obj.extraction_status == 'Completed' else 'Flagged'

        db.session.commit()
        return extracted_data_obj.to_dict()

    @staticmethod
    def get_extracted_data(document_id: int) -> dict:
        """Retrieves extracted OCR financial data for document ID."""
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        extracted_data_obj = ExtractedData.query.filter_by(document_id=doc.id).first()
        if not extracted_data_obj:
            # If not processed yet, run OCR on demand
            return OCRService.run_ocr_for_document(document_id)

        return extracted_data_obj.to_dict()

    @staticmethod
    def get_raw_ocr_text(document_id: int) -> dict:
        """Retrieves raw unformatted OCR text output for debugging and verification."""
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        extracted_data_obj = ExtractedData.query.filter_by(document_id=doc.id).first()
        if not extracted_data_obj or not extracted_data_obj.raw_text:
            data = OCRService.run_ocr_for_document(document_id)
            raw_text = data.get('raw_text', '')
        else:
            raw_text = extracted_data_obj.raw_text

        return {
            "document_id": document_id,
            "raw_text": raw_text,
            "raw_ocr_text": raw_text
        }

    @staticmethod
    def reprocess_ocr(document_id: int) -> dict:
        """Forces re-running OCR pipeline on existing document."""
        return OCRService.run_ocr_for_document(document_id)

    @staticmethod
    def update_manual_corrections(document_id: int, payload: dict, user_id: int = None) -> dict:
        """
        Applies manual field corrections submitted by user/auditor.
        Maintains an audit log in correction_history.
        """
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        extracted_data_obj = ExtractedData.query.filter_by(document_id=doc.id).first()
        if not extracted_data_obj:
            raise APIError(f"No OCR extracted record found for document #{document_id}", status_code=404)

        history = extracted_data_obj.correction_history or []

        changes = {}
        fields_to_check = [
            'invoice_number', 'invoice_date', 'company_name', 'vendor_name',
            'customer_name', 'gst_number', 'pan_number', 'total_amount',
            'taxable_amount', 'cgst', 'sgst', 'igst', 'total_tax',
            'billing_address', 'shipping_address'
        ]

        for field in fields_to_check:
            if field in payload:
                new_val = payload[field]
                old_val = getattr(extracted_data_obj, field)

                # Special date handling
                if field == 'invoice_date' and new_val:
                    try:
                        parsed_date = datetime.strptime(str(new_val), '%Y-%m-%d').date()
                        if old_val != parsed_date:
                            changes[field] = {'old': str(old_val), 'new': str(parsed_date)}
                            extracted_data_obj.invoice_date = parsed_date
                    except Exception:
                        pass
                else:
                    if str(old_val) != str(new_val):
                        changes[field] = {'old': str(old_val), 'new': str(new_val)}
                        setattr(extracted_data_obj, field, new_val)

        if changes:
            audit_entry = {
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'user_id': user_id,
                'changes': changes
            }
            history.append(audit_entry)
            extracted_data_obj.correction_history = history
            extracted_data_obj.is_manually_corrected = True
            extracted_data_obj.extraction_status = 'Completed'

        db.session.commit()
        return extracted_data_obj.to_dict()
