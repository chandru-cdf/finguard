import 'api_service.dart';

/// Network API Service for FinGuard Notifications & FCM Device Tokens
class NotificationApiService {
  /// Fetch user notifications and unread count
  static Future<Map<String, dynamic>> getNotifications() async {
    final response = await ApiService.get('/notifications');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return response['data'] as Map<String, dynamic>;
    }
    return {'notifications': [], 'unread_count': 0};
  }

  /// Mark single notification as read
  static Future<void> markAsRead(int notificationId) async {
    await ApiService.put('/notifications/$notificationId/read');
  }

  /// Mark all user notifications as read
  static Future<void> markAllAsRead() async {
    await ApiService.put('/notifications/read-all');
  }

  /// Register FCM device token
  static Future<void> registerDeviceToken(String token, {String platform = 'android'}) async {
    await ApiService.post('/notifications/device-token', body: {
      'device_token': token,
      'platform': platform,
    });
  }
}
