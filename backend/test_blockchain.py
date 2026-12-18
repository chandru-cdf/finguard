"""
Phase 7: Blockchain & Document Integrity Verification Test Suite for FinGuard.

Tests:
1. SHA-256 document hashing from file bytes
2. Same file produces identical hash
3. Modified file produces different hash
4. Blockchain registration & Web3/Ganache contract interaction
5. MySQL persistence in blockchain_records table
6. Integrity verification API returning VERIFIED
7. Tampered document file detection returning TAMPERED
8. Restoring document file restoring VERIFIED status
9. Error handling for invalid document IDs and unauthorized requests
"""

import os
import sys
import unittest
import tempfile
import hashlib
import uuid

# Ensure backend root is on Python path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models.company import Company
from app.models.user import User
from app.models.document import Document
from app.models.blockchain_record import BlockchainRecord
from app.services.blockchain_service import BlockchainService
from flask_jwt_extended import create_access_token


class Phase7BlockchainTestCase(unittest.TestCase):

    def setUp(self):
        """Set up test Flask application, database context, test user, and dummy physical document file."""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Create temporary physical document file with unique content per test run
        self.test_run_id = uuid.uuid4().hex[:8]
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
        self.original_bytes = f"%PDF-1.4 financial invoice document content {self.test_run_id}".encode('utf-8')
        self.temp_file.write(self.original_bytes)
        self.temp_file.close()

        # Fetch or create test user and company
        self.user = User.query.first()
        if not self.user:
            self.company = Company(
                company_name=f"BlockCorp_{self.test_run_id}",
                gst_number=f"27AAA{self.test_run_id[:4].upper()}1Z5",
                email=f"contact_{self.test_run_id}@blockcorp.com",
                phone_number="+919876543210"
            )
            db.session.add(self.company)
            db.session.commit()

            self.user = User(
                full_name="Blockchain Auditor",
                email=f"auditor_{self.test_run_id}@blockcorp.com",
                password_hash="hashed_pw_xyz",
                phone_number="+919876543210",
                role="Auditor",
                company_id=self.company.id
            )
            db.session.add(self.user)
            db.session.commit()
        else:
            self.company = Company.query.get(self.user.company_id) if self.user.company_id else Company.query.first()

        # Generate expected original SHA-256 hash
        self.expected_hash = hashlib.sha256(self.original_bytes).hexdigest()
        unique_file_name = f"test_blockchain_{self.test_run_id}.pdf"

        # Create document record
        self.document = Document(
            company_id=self.company.id if self.company else 1,
            uploaded_by_user_id=self.user.id,
            file_name=unique_file_name,
            original_filename=unique_file_name,
            file_path=self.temp_file.name,
            file_type="pdf",
            file_size=len(self.original_bytes),
            sha256_hash=self.expected_hash,
            status="Pending"
        )
        db.session.add(self.document)
        db.session.commit()

        # Create test client for API requests
        self.client = self.app.test_client()

        # Generate valid JWT token
        with self.app.test_request_context():
            token_identity = {'user_id': self.user.id, 'role': self.user.role, 'email': self.user.email}
            self.jwt_token = create_access_token(identity=token_identity)

        self.auth_headers = {
            'Authorization': f'Bearer {self.jwt_token}'
        }

    def tearDown(self):
        """Clean up test resources."""
        if hasattr(self, 'document') and self.document and self.document.id:
            BlockchainRecord.query.filter_by(document_id=self.document.id).delete()
            db.session.delete(self.document)
            db.session.commit()

        db.session.remove()
        self.app_context.pop()

        if os.path.exists(self.temp_file.name):
            try:
                os.remove(self.temp_file.name)
            except OSError:
                pass

    def test_01_sha256_hash_generation(self):
        """Test SHA-256 hashing directly from document file bytes."""
        generated_hash = BlockchainService.generate_document_sha256(self.temp_file.name)
        self.assertEqual(len(generated_hash), 64)
        self.assertEqual(generated_hash, self.expected_hash)

    def test_02_same_file_produces_same_hash(self):
        """Test that identical file content produces identical SHA-256 hash."""
        hash1 = BlockchainService.generate_document_sha256(self.temp_file.name)
        hash2 = BlockchainService.generate_document_sha256(self.temp_file.name)
        self.assertEqual(hash1, hash2)

    def test_03_modified_file_produces_different_hash(self):
        """Test that altering document content alters the generated hash."""
        hash_before = BlockchainService.generate_document_sha256(self.temp_file.name)
        
        # Modify file bytes
        with open(self.temp_file.name, "wb") as f:
            f.write(f"%PDF-1.4 TAMPERED CONTENT ALTERED INVOICE {self.test_run_id}".encode('utf-8'))

        hash_after = BlockchainService.generate_document_sha256(self.temp_file.name)
        self.assertNotEqual(hash_before, hash_after)

    def test_04_register_document_on_blockchain(self):
        """Test registering document hash on blockchain service and MySQL database."""
        record_dict = BlockchainService.register_document_on_blockchain(self.document.id)
        self.assertIsNotNone(record_dict)
        self.assertEqual(record_dict['document_id'], self.document.id)
        self.assertEqual(record_dict['document_hash'], self.expected_hash)
        self.assertTrue(record_dict['transaction_hash'].startswith('0x'))

        # Check DB record persistence
        record_in_db = db.session.query(BlockchainRecord).filter_by(document_id=self.document.id).first()
        self.assertIsNotNone(record_in_db)
        self.assertEqual(record_in_db.document_hash, self.expected_hash)

    def test_05_verification_api_verified(self):
        """Test document integrity verification endpoint returning VERIFIED for unchanged file."""
        # Anchor document first
        BlockchainService.register_document_on_blockchain(self.document.id)

        response = self.client.post(
            f'/api/v1/blockchain/verify/{self.document.id}',
            headers=self.auth_headers
        )
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertEqual(json_data['status'], 'success')
        data = json_data['data']
        self.assertEqual(data['status'], 'VERIFIED')
        self.assertTrue(data['verification_status'])
        self.assertEqual(data['current_hash'], self.expected_hash)
        self.assertEqual(data['blockchain_hash'], self.expected_hash)

    def test_06_verification_api_tampered(self):
        """CRITICAL TEST: Demonstrate original -> register -> modify file -> verify -> TAMPERED -> restore -> VERIFIED."""
        # Step A: Register hash of original document
        BlockchainService.register_document_on_blockchain(self.document.id)

        # Step B: Modify physical file bytes (simulating tamper attack)
        with open(self.temp_file.name, "wb") as f:
            f.write(f"%PDF-1.4 FORGED INVOICE WITH ALTERED BANK ACCOUNT {self.test_run_id}".encode('utf-8'))

        # Step C: Run verification -> must return TAMPERED
        response = self.client.post(
            f'/api/v1/blockchain/verify/{self.document.id}',
            headers=self.auth_headers
        )
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        data = json_data['data']
        self.assertEqual(data['status'], 'TAMPERED')
        self.assertFalse(data['verification_status'])
        self.assertNotEqual(data['current_hash'], data['blockchain_hash'])

        # Step D: Restore original file bytes
        with open(self.temp_file.name, "wb") as f:
            f.write(self.original_bytes)

        # Step E: Verify again -> must return VERIFIED
        response_restored = self.client.post(
            f'/api/v1/blockchain/verify/{self.document.id}',
            headers=self.auth_headers
        )
        self.assertEqual(response_restored.status_code, 200)
        data_restored = response_restored.get_json()['data']
        self.assertEqual(data_restored['status'], 'VERIFIED')
        self.assertTrue(data_restored['verification_status'])

    def test_07_invalid_document_id(self):
        """Test API behavior for non-existent document ID."""
        response = self.client.get('/api/v1/blockchain/999999', headers=self.auth_headers)
        self.assertEqual(response.status_code, 404)

    def test_08_unauthorized_api_access(self):
        """Test API request without JWT header returns 401 Unauthorized."""
        response = self.client.get(f'/api/v1/blockchain/{self.document.id}')
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()
