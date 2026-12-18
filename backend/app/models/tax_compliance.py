from datetime import datetime, timezone
from app import db

class TaxCompliance(db.Model):
    """TaxCompliance Model storing Phase 7 GST validation and tax calculation results."""
    __tablename__ = 'tax_compliance_results'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(db.BigInteger, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    gst_number = db.Column(db.String(20), nullable=True)
    gst_status = db.Column(
        db.Enum('Valid Format', 'Invalid Format', 'Missing GST', 'Needs Verification', name='gst_status_enum'),
        default='Missing GST',
        nullable=False,
        index=True
    )
    taxable_amount = db.Column(db.Numeric(15, 2), nullable=True)
    cgst = db.Column(db.Numeric(15, 2), nullable=True)
    sgst = db.Column(db.Numeric(15, 2), nullable=True)
    igst = db.Column(db.Numeric(15, 2), nullable=True)
    total_tax = db.Column(db.Numeric(15, 2), nullable=True)
    invoice_total = db.Column(db.Numeric(15, 2), nullable=True)
    tax_calculation_status = db.Column(
        db.Enum('Correct', 'Incorrect', 'Missing Amounts', name='tax_calc_status_enum'),
        default='Missing Amounts',
        nullable=False
    )
    compliance_status = db.Column(
        db.Enum('COMPLIANT', 'NON-COMPLIANT', 'NEEDS REVIEW', name='tax_compliance_status_enum'),
        default='NEEDS REVIEW',
        nullable=False,
        index=True
    )
    compliance_reason = db.Column(db.Text, nullable=True)
    validated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationship
    document = db.relationship('Document', back_populates='tax_compliance')

    def to_dict(self):
        """Serialize TaxCompliance model to JSON dictionary."""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'gst_number': self.gst_number,
            'gst_status': self.gst_status,
            'taxable_amount': float(self.taxable_amount) if self.taxable_amount is not None else None,
            'cgst': float(self.cgst) if self.cgst is not None else None,
            'sgst': float(self.sgst) if self.sgst is not None else None,
            'igst': float(self.igst) if self.igst is not None else None,
            'total_tax': float(self.total_tax) if self.total_tax is not None else None,
            'invoice_total': float(self.invoice_total) if self.invoice_total is not None else None,
            'tax_calculation_status': self.tax_calculation_status,
            'compliance_status': self.compliance_status,
            'compliance_reason': self.compliance_reason or '',
            'validated_at': self.validated_at.isoformat() if self.validated_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<TaxCompliance Doc #{self.document_id} Status: {self.compliance_status} GST: {self.gst_status}>"
