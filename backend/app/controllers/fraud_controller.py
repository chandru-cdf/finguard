from flask import request
from flask_jwt_extended import get_jwt_identity
from app.services.fraud_service import FraudService
from app.utils.errors import success_response, error_response, APIError

class FraudController:
    """Controller handling REST API HTTP requests for ML Fraud Analysis & Risk Assessment."""

    @staticmethod
    def run_fraud_analysis(doc_id: int):
        """POST /documents/<id>/fraud-analysis - Trigger fraud analysis."""
        try:
            data = FraudService.run_fraud_analysis(doc_id)
            return success_response(
                data=data,
                message="ML fraud analysis and risk assessment completed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error executing fraud analysis: {str(e)}", status_code=500)

    @staticmethod
    def get_fraud_result(doc_id: int):
        """GET /documents/<id>/fraud-result - Return latest fraud analysis result."""
        try:
            data = FraudService.get_fraud_result(doc_id)
            return success_response(
                data=data,
                message="Fraud analysis result retrieved successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error retrieving fraud result: {str(e)}", status_code=500)

    @staticmethod
    def reprocess_fraud_analysis(doc_id: int):
        """POST /documents/<id>/fraud-analysis/reprocess - Force re-run analysis."""
        try:
            data = FraudService.reprocess_fraud_analysis(doc_id)
            return success_response(
                data=data,
                message="Document fraud analysis reprocessed successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error reprocessing document fraud analysis: {str(e)}", status_code=500)

    @staticmethod
    def get_fraud_alerts():
        """GET /fraud-alerts - Return list of suspicious and high-risk documents."""
        identity = get_jwt_identity() or {}
        company_id = identity.get('company_id') if isinstance(identity, dict) else None

        try:
            data = FraudService.get_fraud_alerts(company_id=company_id)
            return success_response(
                data=data,
                message="Fraud alerts and risk records retrieved successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error retrieving fraud alerts: {str(e)}", status_code=500)

    @staticmethod
    def submit_auditor_review(doc_id: int):
        """POST /documents/<id>/auditor-review - Submit auditor review action & remarks."""
        payload = request.get_json() or {}
        action = payload.get('action', 'Approve')
        remarks = payload.get('remarks', '')
        identity = get_jwt_identity()
        user_id = identity.get('user_id') if isinstance(identity, dict) else identity

        try:
            data = FraudService.submit_auditor_review(doc_id, action=action, remarks=remarks, auditor_id=user_id)
            return success_response(
                data=data,
                message="Auditor review decision logged successfully.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error processing auditor review: {str(e)}", status_code=500)
