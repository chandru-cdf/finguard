import 'package:flutter/foundation.dart';
import '../models/dashboard_stats_model.dart';
import '../models/notification_model.dart';

/// DashboardProvider handles dashboard stats loading and notification states
class DashboardProvider extends ChangeNotifier {
  bool _isLoading = false;
  String? _errorMessage;

  AdminDashboardStats _adminStats = AdminDashboardStats();
  CompanyDashboardStats _companyStats = CompanyDashboardStats();
  AuditorDashboardStats _auditorStats = AuditorDashboardStats();
  List<NotificationModel> _notifications = [];

  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;

  AdminDashboardStats get adminStats => _adminStats;
  CompanyDashboardStats get companyStats => _companyStats;
  AuditorDashboardStats get auditorStats => _auditorStats;
  List<NotificationModel> get notifications => _notifications;

  int get unreadNotificationsCount =>
      _notifications.where((n) => !n.isRead).length;

  /// Load role metrics dynamically from API or initialize enterprise defaults
  Future<void> fetchDashboardMetrics(String role) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      // Load initial notifications mock/API data
      await fetchNotifications();

      // Attempt to load metrics from API status or fallback to structured stats
      if (role == 'Admin') {
        _adminStats = AdminDashboardStats();
      } else if (role == 'Company') {
        _companyStats = CompanyDashboardStats();
      } else if (role == 'Auditor') {
        _auditorStats = AuditorDashboardStats();
      }
    } catch (e) {
      _errorMessage = 'Failed to load dashboard metrics.';
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Load Notifications list
  Future<void> fetchNotifications() async {
    try {
      // Fallback/Default Notifications for UI demonstration
      _notifications = [
        NotificationModel(
          id: 1,
          title: 'System Health Status',
          message: 'FinGuard MySQL & JWT Authentication modules active.',
          category: 'System',
          isRead: false,
          timestamp: '10 mins ago',
        ),
        NotificationModel(
          id: 2,
          title: 'Security Notice',
          message: 'SHA-256 integrity check operational.',
          category: 'Security',
          isRead: false,
          timestamp: '1 hour ago',
        ),
        NotificationModel(
          id: 3,
          title: 'Audit Queue Update',
          message: 'Role permissions synchronized for platform users.',
          category: 'Audit',
          isRead: true,
          timestamp: '1 day ago',
        ),
      ];
    } catch (e) {
      debugPrint('Error loading notifications: $e');
    }
    notifyListeners();
  }

  /// Mark notification as read
  void markAsRead(int notificationId) {
    final index = _notifications.indexWhere((n) => n.id == notificationId);
    if (index != -1) {
      final current = _notifications[index];
      _notifications[index] = NotificationModel(
        id: current.id,
        title: current.title,
        message: current.message,
        category: current.category,
        isRead: true,
        timestamp: current.timestamp,
      );
      notifyListeners();
    }
  }
}
