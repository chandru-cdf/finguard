import os
import io
import unittest
from flask_jwt_extended import create_access_token
from app import create_app, db
from app.models.company import Company
from app.models.user import User
from app.models.document import Document
from app.models.audit_report import AuditReport
from app.utils.hashing import calculate_sha256

class Phase11SecurityPerformanceTestCase(unittest.TestCase):
    """
    Automated Test Suite for Phase 11: Testing, Security & Performance Optimization.
    Tests file upload security, path traversal prevention, JWT authorization,
    multi-tenant company isolation, API pagination, and error response contracts.
    """

    @classmethod
    def setUpClass(cls):
        cls.app = create_app('default')
        cls.app.config['TESTING'] = True
        cls.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        cls.app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'test_uploads_p11')
        cls.client = cls.app.test_client()

        with cls.app.app_context():
            db.create_all()

            # Check or create Company A and Company B for multi-tenant security testing
            company_a = Company.query.get(1)
            if not company_a:
                company_a = Company(id=1, company_name="Company Alpha Corp", gst_number="27AAAAA0000A1Z5", email="alpha@finguard.com", phone_number="9876543210", is_active=True)
                db.session.add(company_a)

            company_b = Company.query.get(2)
            if not company_b:
                company_b = Company(id=2, company_name="Company Beta Ltd", gst_number="27BBBBB0000B1Z5", email="beta@finguard.com", phone_number="9876543211", is_active=True)
                db.session.add(company_b)

            db.session.commit()

            # Check or create test Users
            user_company_a = User.query.filter_by(email="user.alpha@finguard.com").first()
            if not user_company_a:
                user_company_a = User(id=101, company_id=1, email="user.alpha@finguard.com", full_name="User Alpha", phone_number="9876543210", role="Company", is_active=True)
                user_company_a.set_password("password123")
                db.session.add(user_company_a)

            user_company_b = User.query.filter_by(email="user.beta@finguard.com").first()
            if not user_company_b:
                user_company_b = User(id=102, company_id=2, email="user.beta@finguard.com", full_name="User Beta", phone_number="9876543211", role="Company", is_active=True)
                user_company_b.set_password("password123")
                db.session.add(user_company_b)

            user_auditor = User.query.filter_by(email="auditor.p11@finguard.com").first()
            if not user_auditor:
                user_auditor = User(id=103, company_id=None, email="auditor.p11@finguard.com", full_name="Auditor Dave", phone_number="9876543212", role="Auditor", is_active=True)
                user_auditor.set_password("password123")
                db.session.add(user_auditor)

            db.session.commit()

            cls.user_a_id = user_company_a.id
            cls.user_b_id = user_company_b.id
            cls.auditor_id = user_auditor.id

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            db.session.remove()
        if os.path.exists(cls.app.config['UPLOAD_FOLDER']):
            import shutil
            shutil.rmtree(cls.app.config['UPLOAD_FOLDER'], ignore_errors=True)

    def setUp(self):
        with self.app.app_context():
            self.token_user_a = create_access_token(
                identity=str(self.user_a_id),
                additional_claims={'user_id': self.user_a_id, 'role': 'Company', 'company_id': 1}
            )
            self.token_user_b = create_access_token(
                identity=str(self.user_b_id),
                additional_claims={'user_id': self.user_b_id, 'role': 'Company', 'company_id': 2}
            )
            self.token_auditor = create_access_token(
                identity=str(self.auditor_id),
                additional_claims={'user_id': self.auditor_id, 'role': 'Auditor', 'company_id': None}
            )

            self.headers_user_a = {'Authorization': f'Bearer {self.token_user_a}'}
            self.headers_user_b = {'Authorization': f'Bearer {self.token_user_b}'}
            self.headers_auditor = {'Authorization': f'Bearer {self.token_auditor}'}

    def test_01_password_hashing_security(self):
        """Verify passwords are hashed securely and never stored as plain text."""
        with self.app.app_context():
            user = User.query.get(self.user_a_id)
            self.assertNotEqual(user.password_hash, "password123")
            self.assertTrue(user.check_password("password123"))
            self.assertFalse(user.check_password("wrongpassword"))

    def test_02_jwt_unauthorized_access_rejected(self):
        """Verify endpoints reject requests with missing or invalid JWT tokens."""
        # Missing token
        res_missing = self.client.get('/api/v1/documents')
        self.assertEqual(res_missing.status_code, 401)
        data = res_missing.get_json()
        self.assertEqual(data.get('status'), 'error')

        # Invalid token
        res_invalid = self.client.get('/api/v1/documents', headers={'Authorization': 'Bearer invalid_jwt_token'})
        self.assertEqual(res_invalid.status_code, 401)

    def test_03_path_traversal_prevention_on_upload(self):
        """Verify uploaded filenames with path traversal elements ('../') are sanitized safely."""
        with self.app.app_context():
            import uuid
            file_bytes = f"%PDF-1.4 Mock Document Content for Path Traversal Test {uuid.uuid4()}".encode()
            data = {
                'file': (io.BytesIO(file_bytes), '../../etc/passwd.pdf'),
                'company_id': '1',
                'category': 'Financial Statements',
                'title': 'Path Traversal Test'
            }
            res = self.client.post('/api/v1/documents/upload', data=data, headers=self.headers_user_a, content_type='multipart/form-data')
            self.assertIn(res.status_code, (201, 200))
            payload = res.get_json()
            doc_data = payload.get('data', {})
            # Ensure filename was cleaned and stored within upload directory
            self.assertNotIn('..', doc_data.get('file_name', ''))
            self.assertNotIn('/', doc_data.get('file_name', ''))
            self.assertNotIn('\\', doc_data.get('file_name', ''))

    def test_04_unsupported_file_extension_rejected(self):
        """Verify uploads with unsupported file extensions (.exe, .sh) are safely rejected."""
        data = {
            'file': (io.BytesIO(b"malicious script content"), 'script.exe'),
            'company_id': '1',
            'category': 'Other'
        }
        res = self.client.post('/api/v1/documents/upload', data=data, headers=self.headers_user_a, content_type='multipart/form-data')
        self.assertEqual(res.status_code, 400)
        json_resp = res.get_json()
        self.assertEqual(json_resp.get('status'), 'error')

    def test_05_multi_tenant_company_isolation(self):
        """Verify Company A cannot access or list Company B's documents."""
        with self.app.app_context():
            import uuid
            unique_hash = f"hash_beta_{uuid.uuid4().hex}"
            # Create document for Company B
            doc_b = Document(
                company_id=2,
                uploaded_by_user_id=self.user_b_id,
                file_name=f"company_b_{uuid.uuid4().hex}.pdf",
                original_filename="company_b_financial.pdf",
                title="Company B Secret Doc",
                document_category="Financial Statements",
                file_path=f"/tmp/fake_b_{uuid.uuid4().hex}.pdf",
                file_type="application/pdf",
                file_size=1024,
                sha256_hash=unique_hash,
                status="Pending"
            )
            db.session.add(doc_b)
            db.session.commit()
            doc_b_id = doc_b.id

        # Company A lists documents -> Company B's document must not be present
        res_a = self.client.get('/api/v1/documents', headers=self.headers_user_a)
        self.assertEqual(res_a.status_code, 200)
        docs_a = res_a.get_json().get('data', [])
        doc_ids_a = [d['id'] for d in docs_a]
        self.assertNotIn(doc_b_id, doc_ids_a)

    def test_06_documents_api_pagination(self):
        """Verify document listing pagination (?page=1&limit=2) returns paginated metadata structure."""
        with self.app.app_context():
            import uuid
            # Add multiple documents for Company A
            for i in range(5):
                d = Document(
                    company_id=1,
                    uploaded_by_user_id=self.user_a_id,
                    file_name=f"p11_doc_{i}_{uuid.uuid4().hex}.pdf",
                    original_filename=f"p11_doc_{i}.pdf",
                    title=f"Pagination Doc {i}",
                    document_category="Invoice",
                    file_path=f"/tmp/p11_{i}_{uuid.uuid4().hex}.pdf",
                    file_type="application/pdf",
                    file_size=500 + i,
                    sha256_hash=f"sha256_p11_pagination_{i}_{uuid.uuid4().hex}",
                    status="Pending"
                )
                db.session.add(d)
            db.session.commit()

        # Request page 1 with limit 2
        res = self.client.get('/api/v1/documents?page=1&limit=2', headers=self.headers_user_a)
        self.assertEqual(res.status_code, 200)
        payload = res.get_json().get('data', {})
        self.assertIsInstance(payload, dict)
        self.assertEqual(payload.get('page'), 1)
        self.assertEqual(payload.get('limit'), 2)
        self.assertGreaterEqual(payload.get('total'), 5)
        self.assertEqual(len(payload.get('data', [])), 2)

    def test_07_audit_reports_api_pagination(self):
        """Verify audit reports listing endpoint supports pagination metadata."""
        with self.app.app_context():
            # Add audit reports
            for i in range(3):
                rep = AuditReport(
                    document_id=1,
                    company_id=1,
                    auditor_id=3,
                    overall_result="VERIFIED",
                    audit_status="Completed",
                    risk_score=10.0,
                    risk_level="LOW",
                    report_file_path=f"/tmp/rep_{i}.pdf"
                )
                db.session.add(rep)
            db.session.commit()

        res = self.client.get('/api/v1/audit-reports?page=1&limit=2', headers=self.headers_user_a)
        self.assertEqual(res.status_code, 200)
        payload = res.get_json().get('data', {})
        self.assertIsInstance(payload, dict)
        self.assertEqual(payload.get('page'), 1)
        self.assertEqual(payload.get('limit'), 2)
        self.assertEqual(len(payload.get('data', [])), 2)

if __name__ == '__main__':
    unittest.main()
