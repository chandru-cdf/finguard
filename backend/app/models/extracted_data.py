from datetime import datetime, timezone
from app import db

class ExtractedData(db.Model):
    """ExtractedData Model storing OCR-extracted structured metadata."""
    __tablename__ = 'extracted_data'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(db.BigInteger, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    
    # Financial fields
    invoice_number = db.Column(db.String(100), nullable=True, index=True)
    invoice_date = db.Column(db.Date, nullable=True)
    company_name = db.Column(db.String(255), nullable=True)
    vendor_name = db.Column(db.String(255), nullable=True, index=True)
    customer_name = db.Column(db.String(255), nullable=True)
    gst_number = db.Column(db.String(20), nullable=True)
    pan_number = db.Column(db.String(20), nullable=True)
    total_amount = db.Column(db.Numeric(15, 2), nullable=True)
    taxable_amount = db.Column(db.Numeric(15, 2), nullable=True)
    cgst = db.Column(db.Numeric(15, 2), nullable=True)
    sgst = db.Column(db.Numeric(15, 2), nullable=True)
    igst = db.Column(db.Numeric(15, 2), nullable=True)
    total_tax = db.Column(db.Numeric(15, 2), nullable=True)
    billing_address = db.Column(db.Text, nullable=True)
    shipping_address = db.Column(db.Text, nullable=True)
    
    # Metadata & Quality Control
    raw_text = db.Column(db.Text, nullable=True)
    extraction_status = db.Column(db.String(50), nullable=False, default='Processing', index=True)
    confidence_score = db.Column(db.Numeric(5, 2), nullable=True)
    quality_label = db.Column(db.String(50), nullable=True, default='Medium Quality')
    is_manually_corrected = db.Column(db.Boolean, nullable=False, default=False)
    correction_history = db.Column(db.JSON, nullable=True)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    document = db.relationship('Document', back_populates='extracted_data')

    def to_dict(self):
        """Serialize ExtractedData model to JSON dictionary."""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'invoice_number': self.invoice_number or 'Not Found',
            'invoice_date': self.invoice_date.isoformat() if self.invoice_date else 'Not Found',
            'company_name': self.company_name or 'Not Found',
            'vendor_name': self.vendor_name or 'Not Found',
            'customer_name': self.customer_name or 'Not Found',
            'gst_number': self.gst_number or 'Not Found',
            'pan_number': self.pan_number or 'Not Found',
            'total_amount': float(self.total_amount) if self.total_amount is not None else None,
            'taxable_amount': float(self.taxable_amount) if self.taxable_amount is not None else None,
            'cgst': float(self.cgst) if self.cgst is not None else None,
            'sgst': float(self.sgst) if self.sgst is not None else None,
            'igst': float(self.igst) if self.igst is not None else None,
            'total_tax': float(self.total_tax) if self.total_tax is not None else None,
            'billing_address': self.billing_address or 'Not Found',
            'shipping_address': self.shipping_address or 'Not Found',
            'raw_text': self.raw_text or '',
            'raw_ocr_text': self.raw_text or '',
            'extraction_status': self.extraction_status,
            'confidence_score': float(self.confidence_score) if self.confidence_score is not None else 0.0,
            'quality_label': self.quality_label or 'Medium Quality',
            'is_manually_corrected': self.is_manually_corrected,
            'correction_history': self.correction_history or [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<ExtractedData Doc #{self.document_id} Status: {self.extraction_status} Inv: {self.invoice_number}>"