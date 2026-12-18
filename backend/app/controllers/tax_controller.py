from app.services.tax_service import TaxComplianceService
from app.utils.errors import success_response, error_response, APIError

class TaxController:
    """HTTP REST API Controller for Phase 7 Tax Compliance & GST Validation."""

    @staticmethod
    def run_tax_validation(doc_id: int):
        """POST /documents/<id>/tax-validation"""
        try:
            data = TaxComplianceService.run_tax_validation(doc_id)
            return success_response(
                data=data,
                message="Tax compliance and GST validation executed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error executing tax validation: {str(e)}", status_code=500)

    @staticmethod
    def get_tax_validation(doc_id: int):
        """GET /documents/<id>/tax-validation"""
        try:
            data = TaxComplianceService.get_tax_validation(doc_id)
            return success_response(
                data=data,
                message="Tax compliance validation result retrieved successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error retrieving tax validation: {str(e)}", status_code=500)

    @staticmethod
    def recheck_tax_validation(doc_id: int):
        """POST /documents/<id>/tax-validation/recheck"""
        try:
            data = TaxComplianceService.recheck_tax_validation(doc_id)
            return success_response(
                data=data,
                message="Tax compliance re-validation completed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error re-checking tax validation: {str(e)}", status_code=500)
