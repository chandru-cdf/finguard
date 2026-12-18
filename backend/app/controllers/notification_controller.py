from flask_jwt_extended import get_jwt_identity
from app.services.notification_service import NotificationService
from app.utils.errors import success_response, error_response, APIError

class NotificationController:
    """Controller for Notification HTTP requests."""

    @staticmethod
    def get_notifications():
        """GET /api/v1/notifications"""
        identity = get_jwt_identity()
        user_id = identity.get('user_id') if isinstance(identity, dict) else identity

        try:
            res = NotificationService.get_user_notifications(user_id=int(user_id))
            return success_response(data=res, message="Notifications retrieved successfully.")
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    def mark_read(notification_id: int):
        """PATCH /api/v1/notifications/<id>/read"""
        identity = get_jwt_identity()
        user_id = identity.get('user_id') if isinstance(identity, dict) else identity

        try:
            res = NotificationService.mark_as_read(notification_id=notification_id, user_id=int(user_id))
            return success_response(data=res, message="Notification marked as read.")
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)
