from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.notification_service import NotificationService
from app.utils.errors import success_response, error_response, APIError

notification_bp = Blueprint('notification', __name__)

@notification_bp.route('', methods=['GET'])
@notification_bp.route('/', methods=['GET'])
@jwt_required()
def get_notifications():
    """GET /api/v1/notifications - List user notifications & unread count."""
    try:
        identity = get_jwt_identity()
        user_id = int(identity.get('user_id') if isinstance(identity, dict) else identity)
        res = NotificationService.get_user_notifications(user_id)
        return success_response(data=res, message="Notifications retrieved successfully.")
    except Exception as e:
        return error_response(message=f"Error retrieving notifications: {str(e)}", status_code=500)


@notification_bp.route('/unread', methods=['GET'])
@jwt_required()
def get_unread_notifications():
    """GET /api/v1/notifications/unread - List unread user notifications."""
    try:
        identity = get_jwt_identity()
        user_id = int(identity.get('user_id') if isinstance(identity, dict) else identity)
        res = NotificationService.get_unread_notifications(user_id)
        return success_response(data=res, message="Unread notifications retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving unread notifications: {str(e)}", status_code=500)


@notification_bp.route('/<int:notification_id>/read', methods=['PUT', 'PATCH'])
@jwt_required()
def mark_as_read(notification_id: int):
    """PUT/PATCH /api/v1/notifications/<id>/read - Mark single notification as read."""
    try:
        identity = get_jwt_identity()
        user_id = int(identity.get('user_id') if isinstance(identity, dict) else identity)
        res = NotificationService.mark_as_read(notification_id, user_id)
        return success_response(data=res, message="Notification marked as read.")
    except APIError as e:
        return error_response(message=e.message, status_code=e.status_code)
    except Exception as e:
        return error_response(message=f"Error updating notification: {str(e)}", status_code=500)


@notification_bp.route('/read-all', methods=['PUT', 'POST'])
@jwt_required()
def mark_all_read():
    """PUT /api/v1/notifications/read-all - Mark all user notifications as read."""
    try:
        identity = get_jwt_identity()
        user_id = int(identity.get('user_id') if isinstance(identity, dict) else identity)
        res = NotificationService.mark_all_as_read(user_id)
        return success_response(data=res, message="All notifications marked as read.")
    except Exception as e:
        return error_response(message=f"Error marking notifications read: {str(e)}", status_code=500)


@notification_bp.route('/device-token', methods=['POST'])
@jwt_required()
def register_device_token():
    """POST /api/v1/notifications/device-token - Register/update FCM device token."""
    try:
        identity = get_jwt_identity()
        user_id = int(identity.get('user_id') if isinstance(identity, dict) else identity)

        data = request.get_json() or {}
        token = data.get('device_token')
        platform = data.get('platform', 'android')

        if not token:
            return error_response("device_token string is required.", status_code=400)

        res = NotificationService.register_device_token(user_id, token, platform)
        return success_response(data=res, message="FCM Device Token registered successfully.")
    except APIError as e:
        return error_response(message=e.message, status_code=e.status_code)
    except Exception as e:
        return error_response(message=f"Error registering device token: {str(e)}", status_code=500)


@notification_bp.route('/status', methods=['GET'])
def notifications_status():
    """GET /api/v1/notifications/status - Health check."""
    return success_response(
        data={"module": "Notification & FCM Push Service", "status": "Active & Operational"}
    )
