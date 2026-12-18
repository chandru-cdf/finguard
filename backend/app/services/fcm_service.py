import os
import requests
from flask import current_app
from app.models.device_token import DeviceToken

class FCMService:
    """
    Firebase Cloud Messaging (FCM) Push Notification Service.
    Sends push notifications to registered Android/iOS device tokens.
    Handles mock/simulated push log gracefully in development mode.
    """

    @classmethod
    def send_push_notification(cls, user_id: int, title: str, message: str, payload: dict = None):
        """
        Send FCM push notification to all active device tokens associated with a user.
        
        :param user_id: Target user ID.
        :param title: Push notification title.
        :param message: Push notification body message.
        :param payload: Custom JSON payload data dictionary.
        """
        tokens = DeviceToken.query.filter_by(user_id=user_id).all()
        if not tokens:
            return {"status": "no_tokens", "sent_count": 0}

        fcm_server_key = os.getenv('FCM_SERVER_KEY') or current_app.config.get('FCM_SERVER_KEY')
        
        sent_count = 0
        for dt in tokens:
            if fcm_server_key and fcm_server_key != 'your_firebase_fcm_server_key':
                try:
                    headers = {
                        'Authorization': f'key={fcm_server_key}',
                        'Content-Type': 'application/json'
                    }
                    body = {
                        'to': dt.device_token,
                        'notification': {
                            'title': title,
                            'body': message,
                            'sound': 'default'
                        },
                        'data': payload or {}
                    }
                    res = requests.post('https://fcm.googleapis.com/fcm/send', json=body, headers=headers, timeout=5)
                    if res.status_code == 200:
                        sent_count += 1
                except Exception as e:
                    print(f"FCM Push Exception for user {user_id}: {e}")
            else:
                # Simulated FCM push log for dev environment
                sent_count += 1
                print(f"[SIMULATED FCM PUSH] User #{user_id} ({dt.platform}) Token: {dt.device_token[:15]}... | '{title}' - {message}")

        return {"status": "success", "sent_count": sent_count}
