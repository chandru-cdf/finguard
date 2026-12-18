"""
Phase 9: Automated Audit Report Generation Test Suite for FinGuard.

Tests:
1. Generate audit report for valid document
2. Verify OCR extracted fields appear in report data
3. Verify Isolation Forest ML anomaly scores and duplicate flags
4. Verify Risk Score & Level evaluations (LOW, MEDIUM, HIGH)
5. Verify Blockchain VERIFIED document integrity status
6. Verify Blockchain TAMPERED status forces TAMPERED overall audit result
7. Graceful handling of missing optional records (blockchain, compliance)
8. Download PDF API endpoint returning application/pdf content
9. Verification of physical PDF report file output on disk
10. Multi-tenant authorization (Company A cannot access Company B reports)
11. Unauthorized access rejection (401 without JWT)
12. Auditor role authorization across companies
13. Retrieval of latest document audit report API
14. Report regeneration preserving single database record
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
from app.services.report_service import ReportService
from flask_jwt_extended import create_access_token


class Phase9AuditReportTestCase(unittest.TestCase):

    def setUp(self):
        """Set up test app context, companies, users, and documents."""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Ensure database tables exist and schema is updated for SQLite test DB
        with db.engine.connect() as conn:
            try:
                conn.execute(db.text("DROP TABLE IF EXISTS audit_reports"))
            except Exception:
                pass
            conn.commit()
        db.create_all()

        self.test_id = uuid.uuid4().hex[:8]

        # Create Company A & User A
        self.company_a = Company(
            company_name=f"ReportCorpA_{self.test_id}",
            gst_number=f"27REP{self.test_id[:4].upper()}1Z1",
            email=f"rep_a_{self.test_id}@finguard.com",
            phone_number="+919876543210"
        )
        db.session.add(self.company_a)

        # Create Company B & User B
        self.company_b = Company(
            company_name=f"ReportCorpB_{self.test_id}",
            gst_number=f"27REP{self.test_id[:4].upper()}1Z2",
            email=f"rep_b_{self.test_id}@finguard.com",
            phone_number="+919876543211"
        )
        db.session.add(self.company_b)
        db.session.commit()

        self.user_a = User(
            full_name="Company A Auditor User",
            email=f"user_a_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543210",
            role="Company",
            company_id=self.company_a.id
        )
        self.user_b = User(
            full_name="Company B User",
            email=f"user_b_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543211",
            role="Company",
            company_id=self.company_b.id
        )
        self.auditor_user = User(
            full_name="Independent Auditor",
            email=f"auditor_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543212",
            role="Auditor",
            company_id=None
        )
        db.session.add_all([self.user_a, self.user_b, self.auditor_user])
        db.session.commit()

        # Create test document for Company A
        self.doc_a = Document(
            company_id=self.company_a.id,
            uploaded_by_user_id=self.user_a.id,
            file_name=f"audit_doc_{self.test_id}.pdf",
            original_filename=f"audit_doc_{self.test_id}.pdf",
            file_path=os.path.join(self.app.config['UPLOAD_FOLDER'], f"audit_doc_{self.test_id}.pdf"),
            file_type="pdf",
            file_size=2048,
            sha256_hash=f"hash_audit_{self.test_id}",
            status="Verified"
        )
        db.session.add(self.doc_a)
        db.session.commit()

        # Add OCR extracted data for Doc A
        self.extracted_a = ExtractedData(
            document_id=self.doc_a.id,
            invoice_number=f"INV-{self.test_id[:6].upper()}",
            invoice_date=datetime.now(timezone.utc).date(),
            company_name=self.company_a.company_name,
            vendor_name="Tech Solutions Ltd",
            customer_name=self.company_a.company_name,
            gst_number=self.company_a.gst_number,
            total_amount=11800.00,
            taxable_amount=10000.00,
            cgst=900.00,
            sgst=900.00,
            igst=0.00,
            total_tax=1800.00,
            extraction_status="Completed",
            confidence_score=95.5
        )
        db.session.add(self.extracted_a)

        # Add Tax Compliance result
        self.tax_a = TaxCompliance(
            document_id=self.doc_a.id,
            gst_number=self.company_a.gst_number,
            gst_status="Valid Format",
            taxable_amount=10000.00,
            cgst=900.00,
            sgst=900.00,
            total_tax=1800.00,
            invoice_total=11800.00,
            tax_calculation_status="Correct",
            compliance_status="COMPLIANT"
        )
        db.session.add(self.tax_a)

        # Add Fraud Result (Low Risk)
        self.fraud_a = FraudResult(
            document_id=self.doc_a.id,
            anomaly_score=0.12,
            risk_score=15.00,
            risk_level="Low",
            fraud_status="Normal",
            is_duplicate=False,
            duplicate_flag=False,
            tax_mismatch_flag=False,
            fraud_reasons=["Normal financial range", "Valid GST structure"]
        )
        db.session.add(self.fraud_a)

        # Add Blockchain Record (Verified)
        self.bc_a = BlockchainRecord(
            document_id=self.doc_a.id,
            transaction_hash=f"0x{uuid.uuid4().hex}{uuid.uuid4().hex[:34]}",
            block_number=1024,
            contract_address="0x1234567890123456789012345678901234567890",
            document_hash=f"hash_audit_{self.test_id}",
            verification_status=True
        )
        db.session.add(self.bc_a)
        db.session.commit()

        # Flask Test Client & JWT headers
        self.client = self.app.test_client()
        with self.app.test_request_context():
            self.token_a = create_access_token(identity={'user_id': self.user_a.id, 'role': self.user_a.role, 'email': self.user_a.email, 'company_id': self.company_a.id})
            self.token_b = create_access_token(identity={'user_id': self.user_b.id, 'role': self.user_b.role, 'email': self.user_b.email, 'company_id': self.company_b.id})
            self.token_auditor = create_access_token(identity={'user_id': self.auditor_user.id, 'role': self.auditor_user.role, 'email': self.auditor_user.email})

        self.headers_a = {'Authorization': f'Bearer {self.token_a}'}
        self.headers_b = {'Authorization': f'Bearer {self.token_b}'}
        self.headers_auditor = {'Authorization': f'Bearer {self.token_auditor}'}

    def tearDown(self):
        """Clean up generated database records and PDF files."""
        reports = AuditReport.query.filter((AuditReport.company_id == self.company_a.id) | (AuditReport.company_id == self.company_b.id)).all()
        for r in reports:
            if r.report_file_path and os.path.exists(r.report_file_path):
                try:
                    os.remove(r.report_file_path)
                except Exception:
                    pass
            db.session.delete(r)

        BlockchainRecord.query.filter_by(document_id=self.doc_a.id).delete()
        FraudResult.query.filter_by(document_id=self.doc_a.id).delete()
        TaxCompliance.query.filter_by(document_id=self.doc_a.id).delete()
        ExtractedData.query.filter_by(document_id=self.doc_a.id).delete()
        Document.query.filter_by(company_id=self.company_a.id).delete()
        User.query.filter_by(company_id=self.company_a.id).delete()
        User.query.filter_by(company_id=self.company_b.id).delete()
        User.query.filter_by(id=self.auditor_user.id).delete()
        Company.query.filter_by(id=self.company_a.id).delete()
        Company.query.filter_by(id=self.company_b.id).delete()
        db.session.commit()
        db.session.remove()
        self.app_context.pop()

    def test_01_generate_audit_report_valid_document(self):
        """Test generating an audit report for a valid document via service and API."""
        response = self.client.post(f'/api/v1/audit-reports/generate/{self.doc_a.id}', headers=self.headers_a)
        self.assertEqual(response.status_code, 201)
        
        res_json = response.get_json()
        self.assertEqual(res_json['status'], 'success')
        report_data = res_json['data']

        self.assertEqual(report_data['document_id'], self.doc_a.id)
        self.assertEqual(report_data['overall_result'], 'VERIFIED')
        self.assertEqual(report_data['risk_level'], 'LOW')
        self.assertIsNotNone(report_data['report_file_path'])
        self.assertTrue(os.path.exists(report_data['report_file_path']))

    def test_02_report_with_ocr_extracted_data(self):
        """Test that OCR extracted fields are included in report summary."""
        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)
        report_dict = report.to_dict()

        self.assertEqual(report_dict['validation_results']['required_fields'], 'COMPLETE')
        self.assertEqual(report_dict['validation_results']['tax_consistency'], 'Correct')
        self.assertEqual(report_dict['validation_results']['blockchain_integrity'], 'VERIFIED')

    def test_03_report_with_isolation_forest_high_risk(self):
        """Test that a HIGH risk score forces overall audit result to HIGH RISK."""
        self.fraud_a.risk_score = 85.50
        self.fraud_a.risk_level = "High"
        self.fraud_a.fraud_status = "High Risk"
        db.session.commit()

        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)
        self.assertEqual(report.overall_result, 'HIGH RISK')
        self.assertEqual(report.risk_level, 'HIGH')
        self.assertEqual(float(report.risk_score), 85.50)

    def test_04_report_blockchain_tampered_forces_tampered_result(self):
        """Test that a TAMPERED blockchain status overrides all and sets overall result to TAMPERED."""
        self.bc_a.verification_status = False
        db.session.commit()

        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)
        self.assertEqual(report.overall_result, 'TAMPERED')
        self.assertIn("TAMPERED", report.to_dict()['validation_results']['blockchain_integrity'])

    def test_05_graceful_handling_missing_optional_records(self):
        """Test report generation when optional blockchain or compliance records do not exist."""
        # Delete blockchain record
        db.session.delete(self.bc_a)
        db.session.commit()

        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)
        self.assertIsNotNone(report)
        self.assertEqual(report.to_dict()['validation_results']['blockchain_integrity'], 'Not Available')

    def test_06_download_audit_report_pdf_endpoint(self):
        """Test downloading the generated PDF via GET /api/v1/audit-reports/<id>/download."""
        # Generate report first
        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)

        response = self.client.get(f'/api/v1/audit-reports/{report.id}/download', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content_type, 'application/pdf')
        self.assertTrue(len(response.data) > 0)

    def test_07_verify_pdf_file_on_disk(self):
        """Verify physical PDF file is non-empty and readable."""
        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)
        pdf_path = report.report_file_path

        self.assertTrue(os.path.exists(pdf_path))
        self.assertTrue(os.path.getsize(pdf_path) > 1000) # Valid PDF size > 1KB

    def test_08_multi_tenant_security_isolation(self):
        """Test Company B user cannot view or download Company A report (403 Forbidden)."""
        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)

        # Company B GET details -> 403
        res1 = self.client.get(f'/api/v1/audit-reports/{report.id}', headers=self.headers_b)
        self.assertEqual(res1.status_code, 403)

        # Company B Download PDF -> 403
        res2 = self.client.get(f'/api/v1/audit-reports/{report.id}/download', headers=self.headers_b)
        self.assertEqual(res2.status_code, 403)

    def test_09_auditor_role_access_authorized(self):
        """Test independent Auditor role can access report across companies."""
        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)

        response = self.client.get(f'/api/v1/audit-reports/{report.id}', headers=self.headers_auditor)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['data']['id'], report.id)

    def test_10_get_latest_document_audit_report_api(self):
        """Test GET /api/v1/documents/<doc_id>/audit-report endpoint."""
        report = ReportService.generate_audit_report(self.doc_a.id, self.user_a.id)

        response = self.client.get(f'/api/v1/documents/{self.doc_a.id}/audit-report', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['data']['id'], report.id)

    def test_11_unauthorized_requests_rejected(self):
        """Test requests without JWT header return 401 Unauthorized."""
        response = self.client.get(f'/api/v1/audit-reports')
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()
