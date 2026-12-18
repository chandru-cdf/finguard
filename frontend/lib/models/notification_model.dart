/// Notification Model for System & Audit Alerts
class NotificationModel {
  final int id;
  final String title;
  final String message;
  final String category; // Audit, Security, System, Fraud
  final bool isRead;
  final String timestamp;

  NotificationModel({
    required this.id,
    required this.title,
    required this.message,
    required this.category,
    this.isRead = false,
    required this.timestamp,
  });

  factory NotificationModel.fromJson(Map<String, dynamic> json) {
    return NotificationModel(
      id: json['id'] is int ? json['id'] : int.parse(json['id'].toString()),
      title: json['title'] ?? 'Notification',
      message: json['message'] ?? '',
      category: json['category'] ?? 'System',
      isRead: json['is_read'] ?? json['isRead'] ?? false,
      timestamp: json['timestamp'] ?? json['created_at'] ?? 'Just now',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'message': message,
      'category': category,
      'is_read': isRead,
      'timestamp': timestamp,
    };
  }
}
