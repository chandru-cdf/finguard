from datetime import datetime, timezone
from app import db

class DeviceToken(db.Model):
    """
    DeviceToken Model managing Firebase Cloud Messaging (FCM) tokens
    associated with authenticated users for mobile push notifications.
    """
    __tablename__ = 'device_tokens'

    id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    device_token = db.Column(db.String(500), nullable=False, unique=True, index=True)
    platform = db.Column(db.Enum('android', 'ios', name='platform_enum'), default='android', nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    user = db.relationship('User', back_populates='device_tokens')

    def to_dict(self):
        """Serialize DeviceToken model to JSON dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'device_token': self.device_token,
            'platform': self.platform,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<DeviceToken User #{self.user_id} ({self.platform})>"
