from datetime import datetime, timedelta, timezone
from sqlalchemy import func, case, or_, and_
from app import db
from app.models.document import Document
from app.models.extracted_data import ExtractedData
from app.models.fraud_result import FraudResult
from app.models.tax_compliance import TaxCompliance
from app.models.tampering_result import TamperingResult
from app.models.blockchain_record import BlockchainRecord
from app.models.compliance_schedule import ComplianceSchedule
from app.models.audit_report import AuditReport
from app.models.company import Company

class AnalyticsService:
    @staticmethod
    def _get_start_date(date_range: str):
        """Calculates start datetime cutoff from date_range string ('7d', '30d', '3m', '6m', 'all')."""
        if not date_range or date_range == 'all':
            return None

        now = datetime.now(timezone.utc)
        if date_range == '7d':
            return now - timedelta(days=7)
        elif date_range == '30d':
            return now - timedelta(days=30)
        elif date_range == '3m':
            return now - timedelta(days=90)
        elif date_range == '6m':
            return now - timedelta(days=180)
        return None

    @staticmethod
    def get_company_dashboard_summary(company_id=None, date_range='all'):
        """Calculates real SQL aggregate counts for Company Dashboard metrics."""
        start_date = AnalyticsService._get_start_date(date_range)
        doc_query = Document.query
        if company_id:
            doc_query = doc_query.filter(Document.company_id == company_id)
        if start_date:
            doc_query = doc_query.filter(Document.created_at >= start_date)

        docs = doc_query.all()
        total_documents = len(docs)
        processed_documents = sum(1 for d in docs if d.status in ['Verified', 'Approved', 'Flagged', 'Rejected'])
        pending_documents = sum(1 for d in docs if d.status in ['Pending', 'Processing'])
        verified_documents = sum(1 for d in docs if d.status in ['Verified', 'Approved'])

        # High risk documents query
        fraud_high_query = db.session.query(func.count(FraudResult.id))\
            .join(Document, FraudResult.document_id == Document.id)\
            .filter(or_(FraudResult.risk_level == 'High', FraudResult.risk_level == 'HIGH', FraudResult.risk_score > 70))
        if company_id:
            fraud_high_query = fraud_high_query.filter(Document.company_id == company_id)
        if start_date:
            fraud_high_query = fraud_high_query.filter(Document.created_at >= start_date)
        high_risk_documents = fraud_high_query.scalar() or 0

        # Overdue compliance submissions
        comp_overdue_query = ComplianceSchedule.query.filter_by(status='Overdue')
        if company_id:
            comp_overdue_query = comp_overdue_query.filter_by(company_id=company_id)
        if start_date:
            comp_overdue_query = comp_overdue_query.filter(ComplianceSchedule.created_at >= start_date)
        overdue_submissions = comp_overdue_query.count()

        # Audit reports count
        report_query = AuditReport.query
        if company_id:
            report_query = report_query.filter(or_(AuditReport.company_id == company_id, AuditReport.document.has(company_id=company_id)))
        if start_date:
            report_query = report_query.filter(AuditReport.created_at >= start_date)
        audit_reports_count = report_query.count()

        # Blockchain verified count
        bc_query = db.session.query(func.count(BlockchainRecord.id))\
            .join(Document, BlockchainRecord.document_id == Document.id)\
            .filter(BlockchainRecord.verification_status == True)
        if company_id:
            bc_query = bc_query.filter(Document.company_id == company_id)
        if start_date:
            bc_query = bc_query.filter(Document.created_at >= start_date)
        blockchain_verified = bc_query.scalar() or 0

        return {
            "total_documents": total_documents,
            "processed_documents": processed_documents,
            "pending_documents": pending_documents,
            "verified_documents": verified_documents,
            "high_risk_documents": high_risk_documents,
            "overdue_submissions": overdue_submissions,
            "audit_reports": audit_reports_count,
            "blockchain_verified": blockchain_verified,
            "date_range": date_range
        }

    @staticmethod
    def get_risk_distribution(company_id=None, date_range='all'):
        """Calculates risk level distribution counts (LOW, MEDIUM, HIGH) reusing Phase 6 thresholds."""
        start_date = AnalyticsService._get_start_date(date_range)
        query = db.session.query(FraudResult.risk_level, FraudResult.risk_score)\
            .join(Document, FraudResult.document_id == Document.id)
        
        if company_id:
            query = query.filter(Document.company_id == company_id)
        if start_date:
            query = query.filter(Document.created_at >= start_date)

        results = query.all()
        low_count = 0
        medium_count = 0
        high_count = 0

        for r_level, r_score in results:
            score = float(r_score) if r_score is not None else 0.0
            level = (r_level or '').upper()
            if level == 'HIGH' or score > 70:
                high_count += 1
            elif level == 'MEDIUM' or (score > 30 and score <= 70):
                medium_count += 1
            else:
                low_count += 1

        total = low_count + medium_count + high_count
        return {
            "low": low_count,
            "medium": medium_count,
            "high": high_count,
            "total": total,
            "low_pct": round((low_count / total * 100), 1) if total > 0 else 0.0,
            "medium_pct": round((medium_count / total * 100), 1) if total > 0 else 0.0,
            "high_pct": round((high_count / total * 100), 1) if total > 0 else 0.0
        }

    @staticmethod
    def get_anomaly_summary(company_id=None, date_range='all'):
        """Calculates Isolation Forest anomaly metrics, duplicate records, and tax inconsistencies."""
        start_date = AnalyticsService._get_start_date(date_range)
        query = db.session.query(FraudResult)\
            .join(Document, FraudResult.document_id == Document.id)
        
        if company_id:
            query = query.filter(Document.company_id == company_id)
        if start_date:
            query = query.filter(Document.created_at >= start_date)

        fraud_records = query.all()
        total_analyzed = len(fraud_records)

        anomalies_detected = 0
        normal_records = 0
        duplicate_invoices = 0
        tax_inconsistencies = 0

        for f in fraud_records:
            score = float(f.risk_score or 0.0)
            is_anom = (float(f.anomaly_score or 0.0) > 0.0) or (f.fraud_status != 'Normal') or (score > 30)
            if is_anom:
                anomalies_detected += 1
            else:
                normal_records += 1

            if f.is_duplicate or f.duplicate_flag:
                duplicate_invoices += 1

            if f.tax_mismatch_flag:
                tax_inconsistencies += 1

        return {
            "total_analyzed": total_analyzed,
            "anomalies_detected": anomalies_detected,
            "normal_records": normal_records,
            "duplicate_invoices": duplicate_invoices,
            "tax_inconsistencies": tax_inconsistencies
        }

    @staticmethod
    def get_document_processing_stats(company_id=None, date_range='all'):
        """Calculates document status pipeline counts."""
        start_date = AnalyticsService._get_start_date(date_range)
        query = Document.query
        if company_id:
            query = query.filter(Document.company_id == company_id)
        if start_date:
            query = query.filter(Document.created_at >= start_date)

        docs = query.all()
        doc_ids = [d.id for d in docs]
        if not doc_ids:
            return {
                "total_uploaded": 0,
                "ocr_processed": 0,
                "ocr_failed": 0,
                "fraud_analyzed": 0,
                "blockchain_registered": 0,
                "audit_reports_generated": 0
            }

        ocr_processed = ExtractedData.query.filter(ExtractedData.document_id.in_(doc_ids), ExtractedData.extraction_status == 'Completed').count()
        ocr_failed = ExtractedData.query.filter(ExtractedData.document_id.in_(doc_ids), ExtractedData.extraction_status == 'Failed').count()
        fraud_analyzed = FraudResult.query.filter(FraudResult.document_id.in_(doc_ids)).count()
        blockchain_registered = BlockchainRecord.query.filter(BlockchainRecord.document_id.in_(doc_ids)).count()
        audit_reports_generated = AuditReport.query.filter(AuditReport.document_id.in_(doc_ids)).count()

        return {
            "total_uploaded": len(docs),
            "ocr_processed": ocr_processed,
            "ocr_failed": ocr_failed,
            "fraud_analyzed": fraud_analyzed,
            "blockchain_registered": blockchain_registered,
            "audit_reports_generated": audit_reports_generated
        }

    @staticmethod
    def get_compliance_analytics(company_id=None, date_range='all'):
        """Calculates Phase 8 compliance schedule status breakdown and upcoming deadlines list."""
        start_date = AnalyticsService._get_start_date(date_range)
        query = ComplianceSchedule.query
        if company_id:
            query = query.filter_by(company_id=company_id)
        if start_date:
            query = query.filter(ComplianceSchedule.created_at >= start_date)

        schedules = query.all()
        total = len(schedules)

        completed = sum(1 for s in schedules if s.status == 'Completed')
        pending = sum(1 for s in schedules if s.status in ['Pending', 'Reminder Sent'])
        overdue = sum(1 for s in schedules if s.status == 'Overdue')
        late = sum(1 for s in schedules if s.status == 'Late Submission')

        # Upcoming deadlines (nearest 5 pending schedules)
        upcoming_query = ComplianceSchedule.query.filter(ComplianceSchedule.status.in_(['Pending', 'Reminder Sent']))
        if company_id:
            upcoming_query = upcoming_query.filter_by(company_id=company_id)
        upcoming_schedules = upcoming_query.order_by(ComplianceSchedule.deadline.asc()).limit(5).all()

        return {
            "summary": {
                "total": total,
                "completed": completed,
                "pending": pending,
                "overdue": overdue,
                "late": late,
                "completed_pct": round((completed / total * 100), 1) if total > 0 else 0.0,
                "pending_pct": round((pending / total * 100), 1) if total > 0 else 0.0,
                "overdue_pct": round((overdue / total * 100), 1) if total > 0 else 0.0,
                "late_pct": round((late / total * 100), 1) if total > 0 else 0.0
            },
            "upcoming_deadlines": [s.to_dict() for s in upcoming_schedules]
        }

    @staticmethod
    def get_blockchain_analytics(company_id=None, date_range='all'):
        """Calculates Phase 7 blockchain document integrity statistics."""
        start_date = AnalyticsService._get_start_date(date_range)
        query = db.session.query(BlockchainRecord)\
            .join(Document, BlockchainRecord.document_id == Document.id)
        if company_id:
            query = query.filter(Document.company_id == company_id)
        if start_date:
            query = query.filter(Document.created_at >= start_date)

        records = query.all()
        registered = len(records)
        verified = sum(1 for r in records if r.verification_status is True)
        tampered = sum(1 for r in records if r.verification_status is False)

        doc_count_query = Document.query
        if company_id:
            doc_count_query = doc_count_query.filter_by(company_id=company_id)
        if start_date:
            doc_count_query = doc_count_query.filter(Document.created_at >= start_date)
        total_docs = doc_count_query.count()
        pending_verification = max(0, total_docs - registered)

        return {
            "total_documents": total_docs,
            "registered": registered,
            "verified": verified,
            "tampered": tampered,
            "pending_verification": pending_verification,
            "verified_pct": round((verified / registered * 100), 1) if registered > 0 else 0.0
        }

    @staticmethod
    def get_audit_report_analytics(company_id=None, date_range='all'):
        """Calculates Phase 9 audit report statistics and recent reports list."""
        start_date = AnalyticsService._get_start_date(date_range)
        query = AuditReport.query
        if company_id:
            query = query.filter(or_(AuditReport.company_id == company_id, AuditReport.document.has(company_id=company_id)))
        if start_date:
            query = query.filter(AuditReport.created_at >= start_date)

        reports = query.order_by(AuditReport.created_at.desc()).all()
        total_reports = len(reports)

        verified = sum(1 for r in reports if (r.overall_result or '').upper() == 'VERIFIED')
        needs_review = sum(1 for r in reports if (r.overall_result or '').upper() == 'NEEDS REVIEW')
        high_risk = sum(1 for r in reports if (r.overall_result or '').upper() == 'HIGH RISK')
        tampered = sum(1 for r in reports if (r.overall_result or '').upper() == 'TAMPERED')
        incomplete = sum(1 for r in reports if (r.overall_result or '').upper() == 'INCOMPLETE')

        return {
            "total_reports": total_reports,
            "verified": verified,
            "needs_review": needs_review,
            "high_risk": high_risk,
            "tampered": tampered,
            "incomplete": incomplete,
            "recent_reports": [r.to_dict() for r in reports[:5]]
        }

    @staticmethod
    def get_auditor_dashboard_summary(auditor_id=None, date_range='all'):
        """Calculates Auditor Dashboard overview summary metrics."""
        start_date = AnalyticsService._get_start_date(date_range)
        doc_query = Document.query
        if start_date:
            doc_query = doc_query.filter(Document.created_at >= start_date)

        docs = doc_query.all()
        total_assigned = len(docs)
        pending_reviews = sum(1 for d in docs if d.status in ['Pending', 'Processing'])
        reviewed_documents = sum(1 for d in docs if d.status in ['Approved', 'Verified', 'Rejected'])

        fraud_high = db.session.query(func.count(FraudResult.id))\
            .filter(or_(FraudResult.risk_level == 'High', FraudResult.risk_level == 'HIGH', FraudResult.risk_score > 70))\
            .scalar() or 0

        tampered_docs = db.session.query(func.count(BlockchainRecord.id))\
            .filter(BlockchainRecord.verification_status == False)\
            .scalar() or 0

        requiring_attention = sum(1 for d in docs if d.status in ['Flagged', 'Pending', 'Processing']) + tampered_docs + fraud_high

        return {
            "total_assigned": total_assigned,
            "pending_reviews": pending_reviews,
            "reviewed_documents": reviewed_documents,
            "high_risk_documents": fraud_high,
            "tampered_documents": tampered_docs,
            "requiring_attention": requiring_attention
        }

    @staticmethod
    def get_auditor_priority_documents(auditor_id=None, limit=10, date_range='all'):
        """
        Retrieves priority review document list ordered strictly by audit urgency:
        1. TAMPERED
        2. HIGH RISK
        3. NEEDS REVIEW
        4. MEDIUM RISK
        5. LOW RISK
        """
        start_date = AnalyticsService._get_start_date(date_range)
        doc_query = Document.query
        if start_date:
            doc_query = doc_query.filter(Document.created_at >= start_date)

        docs = doc_query.order_by(Document.created_at.desc()).all()
        priority_list = []

        for d in docs:
            fraud = FraudResult.query.filter_by(document_id=d.id).first()
            bc = BlockchainRecord.query.filter_by(document_id=d.id).first()
            report = AuditReport.query.filter_by(document_id=d.id).order_by(AuditReport.created_at.desc()).first()
            tax = TaxCompliance.query.filter_by(document_id=d.id).first()

            bc_status = "VERIFIED" if (bc and bc.verification_status) else ("TAMPERED" if (bc and not bc.verification_status) else "Pending")
            risk_level = (fraud.risk_level if fraud and fraud.risk_level else "LOW").upper()
            overall_result = report.overall_result if report else ("NEEDS REVIEW" if d.status == 'Flagged' else "PENDING")

            # Determine Priority Rank (1 = highest urgency)
            if bc_status == 'TAMPERED' or overall_result == 'TAMPERED':
                priority_rank = 1
                urgency = 'CRITICAL'
            elif risk_level == 'HIGH' or overall_result == 'HIGH RISK':
                priority_rank = 2
                urgency = 'HIGH'
            elif overall_result == 'NEEDS REVIEW' or (tax and tax.tax_calculation_status == 'Incorrect') or d.status == 'Flagged':
                priority_rank = 3
                urgency = 'MEDIUM'
            elif risk_level == 'MEDIUM':
                priority_rank = 4
                urgency = 'MODERATE'
            else:
                priority_rank = 5
                urgency = 'LOW'

            priority_list.append({
                "document_id": d.id,
                "document_title": d.original_filename or d.file_name,
                "company_id": d.company_id,
                "company_name": d.company.company_name if d.company else "N/A",
                "status": d.status,
                "risk_level": risk_level,
                "risk_score": float(fraud.risk_score) if (fraud and fraud.risk_score is not None) else 0.0,
                "blockchain_status": bc_status,
                "audit_result": overall_result,
                "priority_rank": priority_rank,
                "urgency_label": urgency,
                "created_at": d.created_at.isoformat() if d.created_at else None
            })

        # Sort strictly by priority_rank ascending (1 -> 5) then created_at descending
        priority_list.sort(key=lambda x: (x['priority_rank'], x['created_at'] or ''), reverse=False)
        return priority_list[:limit]
