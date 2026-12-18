import os
from datetime import datetime, timezone
from app import db
from app.models import Document, TamperingResult
from app.forensics import DocumentForensicsEngine
from app.utils.errors import APIError

class TamperingService:
    """
    Business Logic Service for Phase 8 Document Tampering & Forgery Detection.
    Runs document image forensics, evaluates tampering score and status, and persists in DB.
    """

    @staticmethod
    def run_tampering_analysis(document_id: int) -> dict:
        """Executes digital document forensics & forgery detection pipeline for document ID."""
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document ID {document_id} not found.", status_code=404)

        if not os.path.exists(doc.file_path):
            raise APIError(f"Physical document file missing at path: {doc.file_path}", status_code=404)

        # Run Document Forensics Engine
        forensic_res = DocumentForensicsEngine.analyze_document_integrity(
            file_path=doc.file_path,
            reference_hash=doc.sha256_hash
        )

        # Get or create TamperingResult DB record
        tamp_record = TamperingResult.query.filter_by(document_id=doc.id).first()
        if not tamp_record:
            tamp_record = TamperingResult(document_id=doc.id)
            db.session.add(tamp_record)

        tamp_record.tampering_score = forensic_res.get('tampering_score', 0)
        tamp_record.tampering_status = forensic_res.get('tampering_status', 'Low Suspicion')
        tamp_record.detected_indicators = forensic_res.get('detected_indicators', [])
        tamp_record.analysis_summary = forensic_res.get('analysis_summary', '')

        db.session.commit()
        return tamp_record.to_dict()

    @staticmethod
    def get_tampering_result(document_id: int) -> dict:
        """Retrieves existing document tampering analysis result for document ID (runs on-demand if missing)."""
        doc = Document.query.get(document_id)
        if not doc:
            raise APIError(f"Document ID {document_id} not found.", status_code=404)

        tamp_record = TamperingResult.query.filter_by(document_id=doc.id).first()
        if not tamp_record:
            return TamperingService.run_tampering_analysis(document_id)

        return tamp_record.to_dict()

    @staticmethod
    def reprocess_tampering_analysis(document_id: int) -> dict:
        """Forces re-running document forensics & tampering analysis."""
        return TamperingService.run_tampering_analysis(document_id)
