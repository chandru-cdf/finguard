from datetime import datetime, timezone
from app import db

class FraudResult(db.Model):
    """FraudResult Model storing ML fraud detection analysis, risk scores, and anomaly indicators."""
    __tablename__ = 'fraud_results'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(db.BigInteger, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    
    # ML & Risk Scores
    anomaly_score = db.Column(db.Numeric(7, 4), default=0.0000, nullable=False)
    risk_score = db.Column(db.Numeric(5, 2), default=0.00, nullable=False)
    risk_level = db.Column(db.String(20), default='Low', nullable=False, index=True) # Low, Medium, High
    fraud_status = db.Column(db.String(50), default='Normal', nullable=False, index=True) # Normal, Suspicious, High Risk
    
    # Flags
    is_duplicate = db.Column(db.Boolean, default=False, nullable=False)
    duplicate_flag = db.Column(db.Boolean, default=False, nullable=False)
    duplicate_of_document_id = db.Column(db.BigInteger, db.ForeignKey('documents.id', ondelete='SET NULL'), nullable=True, index=True)
    tax_mismatch_flag = db.Column(db.Boolean, default=False, nullable=False)
    
    # Audit Reasons & Version
    fraud_reasons = db.Column(db.JSON, nullable=True)
    model_version = db.Column(db.String(50), default='v1.0-IsolationForest', nullable=False)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    document = db.relationship('Document', foreign_keys=[document_id], back_populates='fraud_result')
    duplicate_of_document = db.relationship('Document', foreign_keys=[duplicate_of_document_id])

    def to_dict(self):
        """Serialize FraudResult model to JSON dictionary."""
        reasons = self.fraud_reasons or []
        if isinstance(reasons, str):
            reasons = [reasons]

        return {
            'id': self.id,
            'document_id': self.document_id,
            'anomaly_score': float(self.anomaly_score) if self.anomaly_score is not None else 0.0,
            'risk_score': float(self.risk_score) if self.risk_score is not None else 0.0,
            'risk_level': self.risk_level,
            'fraud_status': self.fraud_status,
            'is_duplicate': self.is_duplicate or self.duplicate_flag,
            'duplicate_flag': self.duplicate_flag or self.is_duplicate,
            'duplicate_of_document_id': self.duplicate_of_document_id,
            'tax_mismatch_flag': self.tax_mismatch_flag,
            'fraud_reasons': reasons,
            'anomaly_reasons': reasons,
            'model_version': self.model_version,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<FraudResult Doc #{self.document_id} Risk: {self.risk_level} (Score: {self.risk_score}) Status: {self.fraud_status}>"

