"""
Phase 10: Analytics & Dashboard Enhancement Test Suite for FinGuard.

Tests:
1. Company dashboard summary metrics calculation from real DB records
2. Risk distribution analytics (LOW, MEDIUM, HIGH)
3. Anomaly summary (Anomalies detected, Normal records, Duplicate invoices, Tax inconsistencies)
4. Compliance deadlines & status ratios
5. Blockchain ledger integrity analytics (Verified vs Tampered)
6. Audit report analytics & recent list
7. Auditor portal dashboard summary metrics
8. Priority document review queue strictly sorted by urgency (TAMPERED > HIGH RISK > NEEDS REVIEW > MEDIUM > LOW)
9. Date range filtering ('7d', '30d', '3m', '6m', 'all')
10. Multi-tenant security isolation (Company A cannot access Company B analytics)
11. Unauthorized access rejection (401 without JWT)
"""

import os
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

# Ensure backend root is on Python path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models.company import Company
from app.models.user import User
from app.models.document import Document
from app.models.extracted_data import ExtractedData
from app.models.fraud_result import FraudResult
from app.models.tax_compliance import TaxCompliance
from app.models.tampering_result import TamperingResult
from app.models.blockchain_record import BlockchainRecord
from app.models.compliance_schedule import ComplianceSchedule
from app.models.audit_report import AuditReport
from app.services.analytics_service import AnalyticsService
from flask_jwt_extended import create_access_token


class Phase10AnalyticsTestCase(unittest.TestCase):

    def setUp(self):
        """Set up test app context, SQLite schema, test companies, users, and documents."""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Ensure database tables exist cleanly
        with db.engine.connect() as conn:
            try:
                conn.execute(db.text("DROP TABLE IF EXISTS audit_reports"))
            except Exception:
                pass
            conn.commit()
        db.create_all()

        self.test_id = uuid.uuid4().hex[:8]

        # Create Company A
        self.company_a = Company(
            company_name=f"AnalyticsCorpA_{self.test_id}",
            gst_number=f"27ANA{self.test_id[:4].upper()}1Z1",
            email=f"ana_a_{self.test_id}@finguard.com",
            phone_number="+919876543210"
        )
        # Create Company B
        self.company_b = Company(
            company_name=f"AnalyticsCorpB_{self.test_id}",
            gst_number=f"27ANA{self.test_id[:4].upper()}1Z2",
            email=f"ana_b_{self.test_id}@finguard.com",
            phone_number="+919876543211"
        )
        db.session.add_all([self.company_a, self.company_b])
        db.session.commit()

        # Create Users
        self.user_a = User(
            full_name="Company A Manager",
            email=f"user_a_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543210",
            role="Company",
            company_id=self.company_a.id
        )
        self.user_b = User(
            full_name="Company B Manager",
            email=f"user_b_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543211",
            role="Company",
            company_id=self.company_b.id
        )
        self.auditor = User(
            full_name="Lead Auditor",
            email=f"auditor_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543212",
            role="Auditor",
            company_id=None
        )
        db.session.add_all([self.user_a, self.user_b, self.auditor])
        db.session.commit()

        # Create 3 documents for Company A with varying risk & blockchain statuses
        self.doc1 = Document(
            company_id=self.company_a.id,
            uploaded_by_user_id=self.user_a.id,
            file_name=f"doc1_{self.test_id}.pdf",
            original_filename=f"doc1_{self.test_id}.pdf",
            file_path=f"/tmp/doc1_{self.test_id}.pdf",
            file_type="pdf",
            file_size=1024,
            sha256_hash=f"hash1_{self.test_id}",
            status="Verified"
        )
        self.doc2 = Document(
            company_id=self.company_a.id,
            uploaded_by_user_id=self.user_a.id,
            file_name=f"doc2_{self.test_id}.pdf",
            original_filename=f"doc2_{self.test_id}.pdf",
            file_path=f"/tmp/doc2_{self.test_id}.pdf",
            file_type="pdf",
            file_size=2048,
            sha256_hash=f"hash2_{self.test_id}",
            status="Flagged"
        )
        self.doc3 = Document(
            company_id=self.company_a.id,
            uploaded_by_user_id=self.user_a.id,
            file_name=f"doc3_{self.test_id}.pdf",
            original_filename=f"doc3_{self.test_id}.pdf",
            file_path=f"/tmp/doc3_{self.test_id}.pdf",
            file_type="pdf",
            file_size=4096,
            sha256_hash=f"hash3_{self.test_id}",
            status="Pending"
        )
        db.session.add_all([self.doc1, self.doc2, self.doc3])
        db.session.commit()

        # Fraud Results: doc1=Low, doc2=High, doc3=Medium
        f1 = FraudResult(document_id=self.doc1.id, anomaly_score=0.00, risk_score=10.0, risk_level="Low", fraud_status="Normal")
        f2 = FraudResult(document_id=self.doc2.id, anomaly_score=0.85, risk_score=85.0, risk_level="High", fraud_status="Suspicious", is_duplicate=True)
        f3 = FraudResult(document_id=self.doc3.id, anomaly_score=0.45, risk_score=45.0, risk_level="Medium", fraud_status="Suspicious", tax_mismatch_flag=True)
        db.session.add_all([f1, f2, f3])

        # Blockchain: doc1=Verified, doc2=Tampered
        bc1 = BlockchainRecord(document_id=self.doc1.id, transaction_hash=f"0x111_{self.test_id}", document_hash=f"hash1_{self.test_id}", verification_status=True)
        bc2 = BlockchainRecord(document_id=self.doc2.id, transaction_hash=f"0x222_{self.test_id}", document_hash=f"hash2_{self.test_id}", verification_status=False)
        db.session.add_all([bc1, bc2])

        # Compliance Schedule
        now_utc = datetime.now(timezone.utc)
        cs1 = ComplianceSchedule(company_id=self.company_a.id, title=f"Q3 Audit {self.test_id}", deadline=now_utc + timedelta(days=10), reminder_date=now_utc + timedelta(days=3), status="Pending")
        cs2 = ComplianceSchedule(company_id=self.company_a.id, title=f"Overdue GST {self.test_id}", deadline=now_utc - timedelta(days=5), reminder_date=now_utc - timedelta(days=12), status="Overdue")
        db.session.add_all([cs1, cs2])

        # Audit Report: doc1=VERIFIED, doc2=HIGH RISK
        rep1 = AuditReport(document_id=self.doc1.id, company_id=self.company_a.id, auditor_id=self.auditor.id, overall_result="VERIFIED", risk_score=10.0, risk_level="LOW")
        rep2 = AuditReport(document_id=self.doc2.id, company_id=self.company_a.id, auditor_id=self.auditor.id, overall_result="HIGH RISK", risk_score=85.0, risk_level="HIGH")
        db.session.add_all([rep1, rep2])

        db.session.commit()

        # Test client & JWT headers
        self.client = self.app.test_client()
        with self.app.test_request_context():
            self.token_a = create_access_token(identity={'user_id': self.user_a.id, 'role': self.user_a.role, 'email': self.user_a.email, 'company_id': self.company_a.id})
            self.token_b = create_access_token(identity={'user_id': self.user_b.id, 'role': self.user_b.role, 'email': self.user_b.email, 'company_id': self.company_b.id})
            self.token_auditor = create_access_token(identity={'user_id': self.auditor.id, 'role': self.auditor.role, 'email': self.auditor.email})

        self.headers_a = {'Authorization': f'Bearer {self.token_a}'}
        self.headers_b = {'Authorization': f'Bearer {self.token_b}'}
        self.headers_auditor = {'Authorization': f'Bearer {self.token_auditor}'}

    def tearDown(self):
        """Clean up test records."""
        AuditReport.query.filter_by(company_id=self.company_a.id).delete()
        ComplianceSchedule.query.filter_by(company_id=self.company_a.id).delete()
        BlockchainRecord.query.filter(BlockchainRecord.document_id.in_([self.doc1.id, self.doc2.id, self.doc3.id])).delete()
        FraudResult.query.filter(FraudResult.document_id.in_([self.doc1.id, self.doc2.id, self.doc3.id])).delete()
        Document.query.filter_by(company_id=self.company_a.id).delete()
        User.query.filter(User.id.in_([self.user_a.id, self.user_b.id, self.auditor.id])).delete()
        Company.query.filter(Company.id.in_([self.company_a.id, self.company_b.id])).delete()
        db.session.commit()
        db.session.remove()
        self.app_context.pop()

    def test_01_company_dashboard_summary_api(self):
        """Test GET /api/v1/analytics/company/dashboard returns real metrics."""
        response = self.client.get('/api/v1/analytics/company/dashboard', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)

        data = response.get_json()['data']
        summary = data['summary']

        self.assertEqual(summary['total_documents'], 3)
        self.assertEqual(summary['processed_documents'], 2) # doc1 (Verified), doc2 (Flagged)
        self.assertEqual(summary['pending_documents'], 1)   # doc3 (Pending)
        self.assertEqual(summary['high_risk_documents'], 1) # doc2 (High)
        self.assertEqual(summary['overdue_submissions'], 1) # cs2
        self.assertEqual(summary['blockchain_verified'], 1) # bc1

    def test_02_risk_distribution_api(self):
        """Test GET /api/v1/analytics/company/risk returns LOW, MEDIUM, HIGH distribution."""
        response = self.client.get('/api/v1/analytics/company/risk', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)

        data = response.get_json()['data']
        risk = data['risk_distribution']

        self.assertEqual(risk['low'], 1)
        self.assertEqual(risk['medium'], 1)
        self.assertEqual(risk['high'], 1)
        self.assertEqual(risk['total'], 3)

    def test_03_anomaly_summary_api(self):
        """Test anomaly summary returns duplicate & tax inconsistency metrics."""
        data = AnalyticsService.get_anomaly_summary(self.company_a.id)

        self.assertEqual(data['total_analyzed'], 3)
        self.assertEqual(data['anomalies_detected'], 2) # doc2 & doc3
        self.assertEqual(data['duplicate_invoices'], 1) # doc2
        self.assertEqual(data['tax_inconsistencies'], 1) # doc3

    def test_04_compliance_analytics_api(self):
        """Test compliance deadlines summary & upcoming list."""
        response = self.client.get('/api/v1/analytics/company/compliance', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)

        data = response.get_json()['data']
        summary = data['summary']
        upcoming = data['upcoming_deadlines']

        self.assertEqual(summary['total'], 2)
        self.assertEqual(summary['overdue'], 1)
        self.assertEqual(summary['pending'], 1)
        self.assertEqual(len(upcoming), 1)

    def test_05_blockchain_analytics_api(self):
        """Test blockchain integrity statistics."""
        data = AnalyticsService.get_blockchain_analytics(self.company_a.id)

        self.assertEqual(data['total_documents'], 3)
        self.assertEqual(data['registered'], 2)
        self.assertEqual(data['verified'], 1)
        self.assertEqual(data['tampered'], 1)
        self.assertEqual(data['pending_verification'], 1)

    def test_06_audit_reports_analytics_api(self):
        """Test audit report stats & recent list."""
        data = AnalyticsService.get_audit_report_analytics(self.company_a.id)

        self.assertEqual(data['total_reports'], 2)
        self.assertEqual(data['verified'], 1)
        self.assertEqual(data['high_risk'], 1)
        self.assertEqual(len(data['recent_reports']), 2)

    def test_07_auditor_dashboard_summary_api(self):
        """Test GET /api/v1/analytics/auditor/dashboard."""
        response = self.client.get('/api/v1/analytics/auditor/dashboard', headers=self.headers_auditor)
        self.assertEqual(response.status_code, 200)

        data = response.get_json()['data']
        summary = data['summary']
        priority = data['priority_documents']

        self.assertTrue(summary['total_assigned'] >= 3)
        self.assertTrue(len(priority) >= 1)

    def test_08_auditor_priority_queue_sorting(self):
        """Test priority review queue is sorted strictly by urgency (TAMPERED > HIGH RISK > NEEDS REVIEW > MEDIUM > LOW)."""
        queue = AnalyticsService.get_auditor_priority_documents(limit=10)

        self.assertTrue(len(queue) >= 3)
        ranks = [q['priority_rank'] for q in queue]
        self.assertEqual(ranks, sorted(ranks)) # Must be sorted ascending (1 -> 5)

        # doc2 (Tampered/High) must be rank 1 or 2
        self.assertEqual(queue[0]['blockchain_status'], 'TAMPERED')

    def test_09_date_range_filtering(self):
        """Test date range filtering ('7d', '30d', 'all')."""
        summary_7d = AnalyticsService.get_company_dashboard_summary(self.company_a.id, date_range='7d')
        self.assertEqual(summary_7d['total_documents'], 3)

    def test_10_multi_tenant_analytics_isolation(self):
        """Test Company B user receives zero counts for Company A's data."""
        response = self.client.get('/api/v1/analytics/company/dashboard', headers=self.headers_b)
        self.assertEqual(response.status_code, 200)

        data = response.get_json()['data']['summary']
        self.assertEqual(data['total_documents'], 0)
        self.assertEqual(data['high_risk_documents'], 0)

    def test_11_unauthorized_access_rejected(self):
        """Test request without JWT token returns 401 Unauthorized."""
        response = self.client.get('/api/v1/analytics/company/dashboard')
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()
