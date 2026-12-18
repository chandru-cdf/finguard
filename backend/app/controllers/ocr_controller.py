from flask import request
from flask_jwt_extended import get_jwt_identity
from app.services.ocr_service import OCRService
from app.utils.errors import success_response, error_response, APIError

class OCRController:
    """Controller for handling OCR-based financial extraction HTTP requests."""

    @staticmethod
    def run_ocr(doc_id: int):
        """POST /documents/<id>/ocr - Trigger OCR execution on document."""
        try:
            data = OCRService.run_ocr_for_document(doc_id)
            return success_response(
                data=data,
                message="OCR analysis and financial field extraction completed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error executing OCR process: {str(e)}", status_code=500)

    @staticmethod
    def get_ocr_data(doc_id: int):
        """GET /documents/<id>/ocr - Return extracted information."""
        try:
            data = OCRService.get_extracted_data(doc_id)
            return success_response(
                data=data,
                message="Extracted OCR data retrieved successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error retrieving OCR data: {str(e)}", status_code=500)

    @staticmethod
    def reprocess_ocr(doc_id: int):
        """POST /documents/<id>/reprocess-ocr - Force re-run OCR process."""
        try:
            data = OCRService.reprocess_ocr(doc_id)
            return success_response(
                data=data,
                message="Document reprocessed through OCR engine successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error reprocessing document: {str(e)}", status_code=500)

    @staticmethod
    def get_raw_ocr_text(doc_id: int):
        """GET /documents/<id>/ocr/raw - Return raw OCR text."""
        try:
            data = OCRService.get_raw_ocr_text(doc_id)
            return success_response(
                data=data,
                message="Raw unformatted OCR text retrieved successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error retrieving raw OCR text: {str(e)}", status_code=500)

    @staticmethod
    def update_ocr_data(doc_id: int):
        """PUT /documents/<id>/ocr - Submit manual corrections for extracted fields."""
        payload = request.get_json() or {}
        identity = get_jwt_identity()
        user_id = identity.get('user_id') if isinstance(identity, dict) else identity

        try:
            data = OCRService.update_manual_corrections(doc_id, payload, user_id=user_id)
            return success_response(
                data=data,
                message="Extracted financial fields updated and manual audit logged successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error updating extracted data: {str(e)}", status_code=500)
