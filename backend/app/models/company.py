from datetime import datetime, timezone
from app import db

class Company(db.Model):
    """Company Model representing registered enterprise accounts."""
    __tablename__ = 'companies'

    id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), primary_key=True, autoincrement=True)
    company_name = db.Column(db.String(255), nullable=False, index=True)
    gst_number = db.Column(db.String(15), nullable=False, unique=True, index=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    phone_number = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    users = db.relationship('User', back_populates='company', lazy='select', cascade='all, delete-orphan')
    documents = db.relationship('Document', back_populates='company', lazy='select', cascade='all, delete-orphan')
    compliance_schedules = db.relationship('ComplianceSchedule', back_populates='company', lazy='select', cascade='all, delete-orphan')

    def to_dict(self):
        """Serialize Company model to JSON dictionary."""
        return {
            'id': self.id,
            'company_name': self.company_name,
            'gst_number': self.gst_number,
            'email': self.email,
            'phone_number': self.phone_number,
            'address': self.address,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Company {self.company_name} (GST: {self.gst_number})>"
