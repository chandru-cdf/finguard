import logging
from typing import Dict, Any, List
from datetime import datetime, timezone
from app import db
from app.models import Document, ExtractedData, FraudResult, Notification
from app.ml.fraud_detector import FraudDetector
from app.utils.errors import APIError

logger = logging.getLogger(__name__)

class FraudService:
    """
    Business Logic Service for Fraud Analysis, Risk Assessment, Database Storage,
    Reprocessing, Fraud Alerts, and Auditor Sign-Off Decisions.
    """

    _detector_instance = None

    @classmethod
    def get_detector(cls) -> FraudDetector:
        """Singleton accessor for FraudDetector ML engine instance."""
        if cls._detector_instance is None:
            cls._detector_instance = FraudDetector()
        return cls._detector_instance

    @staticmethod
    def run_fraud_analysis(document_id: int) -> Dict[str, Any]:
        """
        Executes complete Phase 6 ML Fraud & Risk Analysis Pipeline:
        Fetch OCR Data -> Retrieve Historical Vendor Context -> Feature Extraction ->
        Isolation Forest Anomaly Scoring -> Duplicate & Tax Checks -> Risk Score (0-100) ->
        DB Storage -> Document Status Update.
        """
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        # 1. Fetch Extracted OCR Data
        ocr_obj = ExtractedData.query.filter_by(document_id=doc.id).first()
        if not ocr_obj:
            # If OCR hasn't been run yet, trigger OCR service on demand
            from app.services.ocr_service import OCRService
            ocr_dict = OCRService.run_ocr_for_document(document_id)
        else:
            ocr_dict = ocr_obj.to_dict()

        # 2. Fetch Historical Records for vendor comparison & duplicate checking
        all_ocr_records = ExtractedData.query.all()
        history = [r.to_dict() for r in all_ocr_records]

        # 3. Execute ML Fraud Detection Engine
        detector = FraudService.get_detector()
        result = detector.analyze_document_fraud(ocr_dict, history)

        # 4. Save/Update FraudResult DB Record
        fraud_obj = FraudResult.query.filter_by(document_id=doc.id).first()
        if not fraud_obj:
            fraud_obj = FraudResult(document_id=doc.id)
            db.session.add(fraud_obj)

        fraud_obj.anomaly_score = result['anomaly_score']
        fraud_obj.risk_score = result['risk_score']
        fraud_obj.risk_level = result['risk_level']
        fraud_obj.fraud_status = result['fraud_status']
        fraud_obj.is_duplicate = result['duplicate_flag']
        fraud_obj.duplicate_flag = result['duplicate_flag']
        fraud_obj.duplicate_of_document_id = result['duplicate_of_document_id']
        fraud_obj.tax_mismatch_flag = result['tax_mismatch_flag']
        fraud_obj.fraud_reasons = result['anomaly_reasons']
        fraud_obj.model_version = result['model_version']

        # 5. Update Parent Document Status & Fraud Flag
        if result['risk_level'] == 'High':
            doc.status = 'Flagged'
            doc.fraud_score = float(result['risk_score'])
        elif result['risk_level'] == 'Medium':
            doc.status = 'Flagged'
            doc.fraud_score = float(result['risk_score'])
        else:
            if doc.status != 'Approved' and doc.status != 'Rejected':
                doc.status = 'Verified'
            doc.fraud_score = float(result['risk_score'])

        # 6. Generate Notification if High Risk Alert
        if result['risk_level'] == 'High':
            notif = Notification(
                user_id=doc.uploaded_by_user_id,
                title="High Risk Financial Anomaly Detected",
                message=f"Document '{doc.original_filename}' flagged with Risk Score {result['risk_score']}/100. Reasons: {', '.join(result['anomaly_reasons'][:2])}",
                notification_type="Alert",
                document_id=doc.id
            )
            db.session.add(notif)

        db.session.commit()
        return fraud_obj.to_dict()

    @staticmethod
    def get_fraud_result(document_id: int) -> Dict[str, Any]:
        """Retrieves latest FraudResult analysis for document."""
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        fraud_obj = FraudResult.query.filter_by(document_id=doc.id).first()
        if not fraud_obj:
            return FraudService.run_fraud_analysis(document_id)

        return fraud_obj.to_dict()

    @staticmethod
    def reprocess_fraud_analysis(document_id: int) -> Dict[str, Any]:
        """Forces re-running ML Fraud Analysis pipeline for document."""
        return FraudService.run_fraud_analysis(document_id)

    @staticmethod
    def get_fraud_alerts(company_id: int = None) -> List[Dict[str, Any]]:
        """
        Retrieves all suspicious and high-risk documents for company/auditor review dashboard.
        """
        query = FraudResult.query.join(Document, FraudResult.document_id == Document.id)
        if company_id:
            query = query.filter(Document.company_id == company_id)

        query = query.filter(FraudResult.risk_level.in_(['Medium', 'High']) | (FraudResult.is_duplicate == True))
        results = query.order_by(FraudResult.created_at.desc()).all()

        alert_list = []
        for r in results:
            item = r.to_dict()
            item['document_title'] = r.document.original_filename if r.document else f"Doc #{r.document_id}"
            item['file_name'] = r.document.file_name if r.document else ""
            alert_list.append(item)

        return alert_list

    @staticmethod
    def submit_auditor_review(document_id: int, action: str, remarks: str = "", auditor_id: int = None) -> Dict[str, Any]:
        """
        Submits auditor sign-off review action ('Approve', 'Reject', 'Request Correction').
        Updates document status and logs decision remarks.
        """
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document with ID {document_id} not found.", status_code=404)

        action_clean = action.strip().capitalize()
        if action_clean not in ['Approve', 'Approved', 'Reject', 'Rejected', 'Request correction', 'Correction']:
            raise APIError("Invalid review action. Allowed: 'Approve', 'Reject', 'Request Correction'", status_code=400)

        if action_clean in ['Approve', 'Approved']:
            doc.status = 'Approved'
        elif action_clean in ['Reject', 'Rejected']:
            doc.status = 'Rejected'
        else:
            doc.status = 'Flagged'

        db.session.commit()

        return {
            "document_id": document_id,
            "status": doc.status,
            "action": action_clean,
            "remarks": remarks,
            "auditor_id": auditor_id,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
