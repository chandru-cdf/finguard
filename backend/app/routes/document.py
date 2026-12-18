from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers.document_controller import DocumentController

document_bp = Blueprint('document', __name__)

@document_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_document():
    """POST /api/v1/documents/upload - Upload financial document."""
    return DocumentController.upload_document()

@document_bp.route('', methods=['GET'])
@document_bp.route('/', methods=['GET'])
@jwt_required()
def get_documents():
    """GET /api/v1/documents - List documents."""
    return DocumentController.get_documents()

@document_bp.route('/<int:doc_id>', methods=['GET'])
@jwt_required()
def get_document_by_id(doc_id: int):
    """GET /api/v1/documents/<id> - Get document details."""
    return DocumentController.get_document_by_id(doc_id)

@document_bp.route('/<int:doc_id>/file', methods=['GET'])
@jwt_required(optional=True)
def preview_document(doc_id: int):
    """GET /api/v1/documents/<id>/file - Stream physical file content for preview/download."""
    return DocumentController.preview_document(doc_id)

@document_bp.route('/<int:doc_id>', methods=['DELETE'])
@jwt_required()
def delete_document(doc_id: int):
    """DELETE /api/v1/documents/<id> - Delete document record & file."""
    return DocumentController.delete_document(doc_id)

# ============================================================================
# Phase 5: OCR-Based Financial Document Extraction Endpoints
# ============================================================================
from app.controllers.ocr_controller import OCRController

@document_bp.route('/<int:doc_id>/ocr', methods=['POST'])
@jwt_required()
def run_document_ocr(doc_id: int):
    """POST /api/v1/documents/<id>/ocr - Run OCR on uploaded document."""
    return OCRController.run_ocr(doc_id)

@document_bp.route('/<int:doc_id>/ocr', methods=['GET'])
@jwt_required()
def get_document_ocr(doc_id: int):
    """GET /api/v1/documents/<id>/ocr - Return extracted information."""
    return OCRController.get_ocr_data(doc_id)

@document_bp.route('/<int:doc_id>/reprocess-ocr', methods=['POST'])
@jwt_required()
def reprocess_document_ocr(doc_id: int):
    """POST /api/v1/documents/<id>/reprocess-ocr - Run OCR again if extraction failed."""
    return OCRController.reprocess_ocr(doc_id)

@document_bp.route('/<int:doc_id>/ocr/raw', methods=['GET'])
@jwt_required()
def get_document_ocr_raw(doc_id: int):
    """GET /api/v1/documents/<id>/ocr/raw - Return raw OCR text."""
    return OCRController.get_raw_ocr_text(doc_id)

@document_bp.route('/<int:doc_id>/ocr', methods=['PUT'])
@jwt_required()
def update_document_ocr(doc_id: int):
    """PUT /api/v1/documents/<id>/ocr - Submit manual corrections for extracted fields."""
    return OCRController.update_ocr_data(doc_id)

# ============================================================================
# Phase 6: Fraud Detection & Risk Assessment Endpoints
# ============================================================================
from app.controllers.fraud_controller import FraudController

@document_bp.route('/<int:doc_id>/fraud-analysis', methods=['POST'])
@jwt_required()
def run_document_fraud_analysis(doc_id: int):
    """POST /api/v1/documents/<id>/fraud-analysis - Run ML fraud analysis."""
    return FraudController.run_fraud_analysis(doc_id)

@document_bp.route('/<int:doc_id>/fraud-result', methods=['GET'])
@jwt_required()
def get_document_fraud_result(doc_id: int):
    """GET /api/v1/documents/<id>/fraud-result - Return fraud assessment result."""
    return FraudController.get_fraud_result(doc_id)

@document_bp.route('/<int:doc_id>/fraud-analysis/reprocess', methods=['POST'])
@jwt_required()
def reprocess_document_fraud_analysis(doc_id: int):
    """POST /api/v1/documents/<id>/fraud-analysis/reprocess - Re-run ML fraud analysis."""
    return FraudController.reprocess_fraud_analysis(doc_id)

@document_bp.route('/fraud-alerts', methods=['GET'])
@jwt_required()
def get_document_fraud_alerts():
    """GET /api/v1/documents/fraud-alerts - Get list of high-risk & suspicious alerts."""
    return FraudController.get_fraud_alerts()

@document_bp.route('/<int:doc_id>/auditor-review', methods=['POST'])
@jwt_required()
def submit_document_auditor_review(doc_id: int):
    """POST /api/v1/documents/<id>/auditor-review - Submit auditor review action & remarks."""
    return FraudController.submit_auditor_review(doc_id)

# ============================================================================
# Phase 7: Tax Compliance & GST Validation Endpoints
# ============================================================================
from app.controllers.tax_controller import TaxController

@document_bp.route('/<int:doc_id>/tax-validation', methods=['POST'])
@jwt_required()
def run_tax_validation(doc_id: int):
    """POST /api/v1/documents/<id>/tax-validation - Run tax compliance check."""
    return TaxController.run_tax_validation(doc_id)

@document_bp.route('/<int:doc_id>/tax-validation', methods=['GET'])
@jwt_required()
def get_tax_validation(doc_id: int):
    """GET /api/v1/documents/<id>/tax-validation - Get tax validation result."""
    return TaxController.get_tax_validation(doc_id)

@document_bp.route('/<int:doc_id>/tax-validation/recheck', methods=['POST'])
@jwt_required()
def recheck_tax_validation(doc_id: int):
    """POST /api/v1/documents/<id>/tax-validation/recheck - Force re-run tax validation."""
    return TaxController.recheck_tax_validation(doc_id)

# ============================================================================
# Phase 8: Document Tampering & Forgery Detection Endpoints
# ============================================================================
from app.controllers.tampering_controller import TamperingController

@document_bp.route('/<int:doc_id>/tampering-analysis', methods=['POST'])
@jwt_required()
def run_tampering_analysis(doc_id: int):
    """POST /api/v1/documents/<id>/tampering-analysis - Run document forensics."""
    return TamperingController.run_tampering_analysis(doc_id)

@document_bp.route('/<int:doc_id>/tampering-result', methods=['GET'])
@jwt_required()
def get_tampering_result(doc_id: int):
    """GET /api/v1/documents/<id>/tampering-result - Get forgery detection result."""
    return TamperingController.get_tampering_result(doc_id)

@document_bp.route('/<int:doc_id>/tampering-analysis/reprocess', methods=['POST'])
@jwt_required()
def reprocess_tampering_analysis(doc_id: int):
    """POST /api/v1/documents/<id>/tampering-analysis/reprocess - Re-run forgery detection."""
    return TamperingController.reprocess_tampering_analysis(doc_id)

# ============================================================================
# Combined Verification Result Endpoint (Phases 5, 6, 7 & 8)
# ============================================================================
from app.services.tax_service import TaxComplianceService
from app.services.tampering_service import TamperingService
from app.services.fraud_service import FraudService
from app.services.ocr_service import OCRService
from app.utils.errors import success_response, error_response

@document_bp.route('/<int:doc_id>/verification-summary', methods=['GET'])
@jwt_required()
def get_combined_verification_summary(doc_id: int):
    """GET /api/v1/documents/<id>/verification-summary - Return aggregated OCR, Tax, Fraud & Tampering status."""
    try:
        ocr_data = OCRService.get_extracted_data(doc_id)
        tax_data = TaxComplianceService.get_tax_validation(doc_id)
        fraud_data = FraudService.get_fraud_result(doc_id)
        tampering_data = TamperingService.get_tampering_result(doc_id)

        ocr_status = ocr_data.get('extraction_status', 'Completed')
        tax_status = tax_data.get('compliance_status', 'NEEDS REVIEW')
        fraud_risk = fraud_data.get('risk_level', 'Low')
        tampering_status = tampering_data.get('tampering_status', 'Low Suspicion')

        # Overall Status logic as per specification:
        # If Tax = Non-Compliant OR Tampering = Suspicious/High Suspicion OR Fraud = High Risk -> "Needs Auditor Review"
        requires_manual_review = (
            tax_status == 'NON-COMPLIANT' or
            tampering_status in ('Suspicious', 'High Suspicion', 'Needs Manual Review') or
            fraud_risk == 'High'
        )

        overall_status = "Needs Auditor Review" if requires_manual_review else "Compliant & Verified"

        return success_response(
            data={
                "document_id": doc_id,
                "overall_status": overall_status,
                "requires_manual_review": requires_manual_review,
                "ocr_status": ocr_status,
                "tax_compliance": tax_data,
                "fraud_detection": fraud_data,
                "document_integrity": tampering_data,
            },
            message="Combined verification summary retrieved successfully."
        )
    except Exception as e:
        return error_response(message=f"Error generating verification summary: {str(e)}", status_code=500)



