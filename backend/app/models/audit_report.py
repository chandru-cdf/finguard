from datetime import datetime, timezone
from app import db

class AuditReport(db.Model):
    """AuditReport Model storing auditor evaluation reports, scores, PDF paths, and overall findings."""
    __tablename__ = 'audit_reports'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, index=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=True, index=True)
    auditor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    
    overall_result = db.Column(db.String(50), default='VERIFIED', nullable=False, index=True)
    audit_status = db.Column(
        db.Enum('Pending', 'Approved', 'Flagged', 'Rejected', 'Completed', name='audit_statuses'),
        default='Approved',
        nullable=False,
        index=True
    )
    auditor_notes = db.Column(db.Text, nullable=True)
    compliance_score = db.Column(db.Numeric(5, 2), nullable=True, default=100.00)
    risk_score = db.Column(db.Numeric(5, 2), nullable=True, default=0.00)
    risk_level = db.Column(db.String(20), nullable=False, default='LOW', index=True)
    report_file_path = db.Column(db.String(500), nullable=True)
    report_summary = db.Column(db.JSON, nullable=True)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    document = db.relationship('Document', back_populates='audit_reports')
    auditor = db.relationship('User', back_populates='audit_reports')
    company = db.relationship('Company', lazy='select')

    def to_dict(self):
        """Serialize AuditReport model to JSON dictionary."""
        summary = self.report_summary or {}
        if isinstance(summary, str):
            import json
            try:
                summary = json.loads(summary)
            except Exception:
                summary = {}

        return {
            'id': self.id,
            'report_id': self.id,
            'document_id': self.document_id,
            'company_id': self.company_id or (self.document.company_id if self.document else None),
            'company_name': self.company.company_name if self.company else (self.document.company.company_name if self.document and self.document.company else None),
            'auditor_id': self.auditor_id,
            'auditor_name': self.auditor.full_name if self.auditor else 'System Auditor',
            'overall_result': self.overall_result or 'VERIFIED',
            'audit_status': self.audit_status,
            'auditor_notes': self.auditor_notes or '',
            'compliance_score': float(self.compliance_score) if self.compliance_score is not None else 100.0,
            'risk_score': float(self.risk_score) if self.risk_score is not None else 0.0,
            'risk_level': self.risk_level or 'LOW',
            'report_file_path': self.report_file_path,
            'download_url': f"/api/v1/audit-reports/{self.id}/download",
            'report_summary': summary,
            'observations': summary.get('observations', []),
            'recommendations': summary.get('recommendations', []),
            'validation_results': summary.get('validation_results', {}),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<AuditReport #{self.id} Doc #{self.document_id} Result: {self.overall_result} Risk: {self.risk_level}>"

