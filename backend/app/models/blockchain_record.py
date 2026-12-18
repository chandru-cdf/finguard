from datetime import datetime, timezone
from app import db

class BlockchainRecord(db.Model):
    """BlockchainRecord Model anchoring document SHA-256 hashes to Ganache/Ethereum transaction logs."""
    __tablename__ = 'blockchain_records'

    id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), primary_key=True, autoincrement=True)
    document_id = db.Column(db.BigInteger, db.ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, unique=True, index=True)
    transaction_hash = db.Column(db.String(66), nullable=False, unique=True, index=True)
    block_number = db.Column(db.BigInteger, nullable=True)
    contract_address = db.Column(db.String(42), nullable=True)
    document_hash = db.Column(db.String(64), nullable=False, index=True)
    blockchain_timestamp = db.Column(db.DateTime, nullable=True)
    verification_status = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    document = db.relationship('Document', back_populates='blockchain_record')

    def to_dict(self):
        """Serialize BlockchainRecord model to JSON dictionary."""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'transaction_hash': self.transaction_hash,
            'block_number': self.block_number,
            'contract_address': self.contract_address,
            'document_hash': self.document_hash,
            'blockchain_timestamp': self.blockchain_timestamp.isoformat() if self.blockchain_timestamp else None,
            'verification_status': self.verification_status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<BlockchainRecord Doc #{self.document_id} Tx: {self.transaction_hash[:10]}...>"
