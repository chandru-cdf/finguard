from app.services.tampering_service import TamperingService
from app.utils.errors import success_response, error_response, APIError

class TamperingController:
    """HTTP REST API Controller for Phase 8 Document Tampering & Forgery Detection."""

    @staticmethod
    def run_tampering_analysis(doc_id: int):
        """POST /documents/<id>/tampering-analysis"""
        try:
            data = TamperingService.run_tampering_analysis(doc_id)
            return success_response(
                data=data,
                message="Document tampering & digital forensics analysis completed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error executing tampering analysis: {str(e)}", status_code=500)

    @staticmethod
    def get_tampering_result(doc_id: int):
        """GET /documents/<id>/tampering-result"""
        try:
            data = TamperingService.get_tampering_result(doc_id)
            return success_response(
                data=data,
                message="Document tampering result retrieved successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error retrieving tampering result: {str(e)}", status_code=500)

    @staticmethod
    def reprocess_tampering_analysis(doc_id: int):
        """POST /documents/<id>/tampering-analysis/reprocess"""
        try:
            data = TamperingService.reprocess_tampering_analysis(doc_id)
            return success_response(
                data=data,
                message="Document tampering analysis reprocessed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error reprocessing document tampering analysis: {str(e)}", status_code=500)
