from datetime import datetime, timezone
from app import db

class Document(db.Model):
    """Document Model tracking uploaded financial files, SHA-256 hashes, and processing statuses."""
    __tablename__ = 'documents'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    company_id = db.Column(db.BigInteger, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    uploaded_by_user_id = db.Column(db.BigInteger, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    file_name = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_type = db.Column(db.String(50), nullable=False)
    file_size = db.Column(db.BigInteger, nullable=False)
    sha256_hash = db.Column(db.String(64), nullable=False, unique=True, index=True)
    document_category = db.Column(db.String(100), default='Financial Statements', nullable=False, index=True)
    title = db.Column(db.String(255), nullable=True)
    description = db.Column(db.String(500), nullable=True)
    status = db.Column(
        db.Enum('Pending', 'Processing', 'Verified', 'Flagged', 'Approved', 'Rejected', name='document_status'),
        default='Pending',
        nullable=False,
        index=True
    )
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    company = db.relationship('Company', back_populates='documents')
    uploader = db.relationship('User', back_populates='uploaded_documents')
    extracted_data = db.relationship('ExtractedData', back_populates='document', uselist=False, cascade='all, delete-orphan')
    fraud_result = db.relationship('FraudResult', foreign_keys='FraudResult.document_id', back_populates='document', uselist=False, cascade='all, delete-orphan')
    tax_compliance = db.relationship('TaxCompliance', back_populates='document', uselist=False, cascade='all, delete-orphan')
    tampering_result = db.relationship('TamperingResult', back_populates='document', uselist=False, cascade='all, delete-orphan')
    blockchain_record = db.relationship('BlockchainRecord', back_populates='document', uselist=False, cascade='all, delete-orphan')
    audit_reports = db.relationship('AuditReport', back_populates='document', lazy='select', cascade='all, delete-orphan')

    def to_dict(self):
        """Serialize Document model to JSON dictionary."""
        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.company_name if self.company else None,
            'uploaded_by_user_id': self.uploaded_by_user_id,
            'uploader_name': self.uploader.full_name if self.uploader else None,
            'file_name': self.file_name,
            'original_filename': self.original_filename,
            'title': self.title or self.original_filename,
            'description': self.description or '',
            'document_category': self.document_category or 'Financial Statements',
            'file_path': self.file_path,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'sha256_hash': self.sha256_hash,
            'status': self.status,
            'file_url': f"/api/v1/documents/{self.id}/file",
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Document {self.original_filename} (Status: {self.status})>"
