from datetime import datetime, timezone
from app import db
from app.models.notification import Notification
from app.models.device_token import DeviceToken
from app.services.fcm_service import FCMService
from app.utils.errors import APIError

class NotificationService:
    """Business service layer for user notifications, unread tracking, and device token registration."""

    @staticmethod
    def get_user_notifications(user_id: int):
        """Retrieves all notifications for a specific user ordered by latest first."""
        notifications = Notification.query.filter_by(user_id=user_id).order_by(Notification.created_at.desc()).all()
        unread_count = Notification.query.filter_by(user_id=user_id, is_read=False).count()
        return {
            'notifications': [n.to_dict() for n in notifications],
            'unread_count': unread_count
        }

    @staticmethod
    def get_unread_notifications(user_id: int):
        """Retrieves only unread notifications for a specific user."""
        unread = Notification.query.filter_by(user_id=user_id, is_read=False).order_by(Notification.created_at.desc()).all()
        return {
            'unread_notifications': [n.to_dict() for n in unread],
            'unread_count': len(unread)
        }

    @staticmethod
    def mark_as_read(notification_id: int, user_id: int):
        """Marks a specific notification as read."""
        notification = db.session.get(Notification, notification_id)
        if not notification:
            raise APIError(f"Notification ID {notification_id} not found.", status_code=404)

        if notification.user_id != user_id:
            raise APIError("Forbidden: Cannot modify another user's notifications.", status_code=403)

        notification.is_read = True
        db.session.commit()
        return notification.to_dict()

    @staticmethod
    def mark_all_as_read(user_id: int):
        """Marks all notifications for a user as read."""
        unread_items = Notification.query.filter_by(user_id=user_id, is_read=False).all()
        for item in unread_items:
            item.is_read = True
        db.session.commit()
        return {
            'message': f"Marked {len(unread_items)} notifications as read.",
            'updated_count': len(unread_items)
        }

    @staticmethod
    def register_device_token(user_id: int, token: str, platform: str = 'android'):
        """Registers or updates FCM device token for authenticated user."""
        if not token:
            raise APIError("Device token string cannot be empty.", status_code=400)

        platform_clean = str(platform).lower()
        if platform_clean not in ['android', 'ios']:
            platform_clean = 'android'

        existing = DeviceToken.query.filter_by(device_token=token).first()
        if existing:
            existing.user_id = user_id
            existing.platform = platform_clean
            existing.updated_at = datetime.now(timezone.utc)
            record = existing
        else:
            record = DeviceToken(
                user_id=user_id,
                device_token=token,
                platform=platform_clean
            )
            db.session.add(record)

        db.session.commit()
        return record.to_dict()

    @staticmethod
    def create_notification(user_id: int, title: str, message: str, type: str = 'Info', company_id: int = None, related_schedule_id: int = None):
        """Creates a notification record and sends FCM push notification."""
        now_utc = datetime.now(timezone.utc)
        notification = Notification(
            user_id=user_id,
            company_id=company_id,
            title=title,
            message=message,
            type=type,
            related_schedule_id=related_schedule_id,
            is_read=False,
            sent_at=now_utc
        )
        db.session.add(notification)
        db.session.commit()

        # Trigger FCM push notification asynchronously / best-effort
        try:
            FCMService.send_push_notification(
                user_id=user_id,
                title=title,
                message=message,
                payload={
                    'notification_id': notification.id,
                    'type': type,
                    'related_schedule_id': related_schedule_id
                }
            )
        except Exception:
            pass

        return notification.to_dict()
