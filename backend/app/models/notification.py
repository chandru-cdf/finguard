from datetime import datetime, timezone
from app import db

class Notification(db.Model):
    """Notification Model managing user alerts, deadline warnings, and compliance reminders."""
    __tablename__ = 'notifications'

    id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    company_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=True, index=True)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(
        db.Enum('Alert', 'Info', 'Warning', 'System', 'Reminder', 'Overdue', 'Submission', 'Success', 'Fraud', name='notification_types'),
        default='Info',
        nullable=False
    )
    related_schedule_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('compliance_schedules.id', ondelete='SET NULL'), nullable=True, index=True)
    is_read = db.Column(db.Boolean, default=False, nullable=False, index=True)
    sent_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    user = db.relationship('User', back_populates='notifications')
    company = db.relationship('Company', lazy='select')
    compliance_schedule = db.relationship('ComplianceSchedule', back_populates='notifications', lazy='select')

    def to_dict(self):
        """Serialize Notification model to JSON dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'company_id': self.company_id,
            'title': self.title,
            'message': self.message,
            'type': self.type,
            'related_schedule_id': self.related_schedule_id,
            'is_read': self.is_read,
            'sent_at': self.sent_at.isoformat() if self.sent_at else (self.created_at.isoformat() if self.created_at else None),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Notification '{self.title}' (User #{self.user_id}, Read: {self.is_read})>"
