from datetime import datetime, timezone
from app import db

class User(db.Model):
    """User Model managing authentication, user profiles, and roles."""
    __tablename__ = 'users'

    id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), primary_key=True, autoincrement=True)
    company_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('companies.id', ondelete='SET NULL'), nullable=True, index=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    role = db.Column(db.Enum('Admin', 'Company', 'Auditor', name='user_roles'), default='Company', nullable=False, index=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    company = db.relationship('Company', back_populates='users')
    uploaded_documents = db.relationship('Document', back_populates='uploader', lazy='select', cascade='all, delete-orphan')
    audit_reports = db.relationship('AuditReport', back_populates='auditor', lazy='select', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', back_populates='user', lazy='select', cascade='all, delete-orphan')
    device_tokens = db.relationship('DeviceToken', back_populates='user', lazy='select', cascade='all, delete-orphan')

    def to_dict(self, include_sensitive=False):
        """Serialize User model to JSON dictionary."""
        data = {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.company_name if self.company else None,
            'full_name': self.full_name,
            'email': self.email,
            'phone_number': self.phone_number,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        if include_sensitive:
            data['password_hash'] = self.password_hash
        return data

    def set_password(self, password: str):
        """Hashes and sets password using bcrypt."""
        from app.utils.security import hash_password
        self.password_hash = hash_password(password)

    def check_password(self, password: str) -> bool:
        """Verifies plain password against stored bcrypt hash."""
        from app.utils.security import check_password
        return check_password(password, self.password_hash)

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
