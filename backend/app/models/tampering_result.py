from datetime import datetime, timezone
from app import db

class TamperingResult(db.Model):
    """TamperingResult Model storing Phase 8 document image forensics and forgery detection results."""
    __tablename__ = 'document_tampering_results'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(db.BigInteger, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    tampering_score = db.Column(db.Integer, nullable=False, default=0)
    tampering_status = db.Column(
        db.Enum('Low Suspicion', 'Suspicious', 'High Suspicion', 'Needs Manual Review', name='tampering_status_enum'),
        default='Low Suspicion',
        nullable=False,
        index=True
    )
    detected_indicators = db.Column(db.JSON, nullable=True)
    analysis_summary = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationship
    document = db.relationship('Document', back_populates='tampering_result')

    def to_dict(self):
        """Serialize TamperingResult model to JSON dictionary."""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'tampering_score': self.tampering_score,
            'tampering_status': self.tampering_status,
            'detected_indicators': self.detected_indicators or [],
            'analysis_summary': self.analysis_summary or '',
            'analyzed_at': self.created_at.isoformat() if self.created_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    def __repr__(self):
        return f"<TamperingResult Doc #{self.document_id} Score: {self.tampering_score} Status: {self.tampering_status}>"
