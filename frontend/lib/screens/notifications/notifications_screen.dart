import 'package:flutter/material.dart';
import '../../services/notification_api_service.dart';
import '../../theme/colors.dart';
import '../../widgets/finguard_card.dart';

/// Clean Modern Notifications Screen
class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  List<Map<String, dynamic>> _notifications = [];
  int _unreadCount = 0;
  bool _isLoading = true;
  String _selectedFilter = 'All';

  @override
  void initState() {
    super.initState();
    _fetchNotifications();
  }

  Future<void> _fetchNotifications() async {
    try {
      final res = await NotificationApiService.getNotifications();
      if (mounted) {
        setState(() {
          _notifications = List<Map<String, dynamic>>.from(res['notifications'] ?? []);
          _unreadCount = res['unread_count'] ?? 0;
          _isLoading = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  Future<void> _markAllRead() async {
    try {
      await NotificationApiService.markAllAsRead();
      setState(() {
        for (var n in _notifications) {
          n['is_read'] = true;
        }
        _unreadCount = 0;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('All notifications marked as read.'),
            backgroundColor: AppColors.darkSurface,
          ),
        );
      }
    } catch (_) {}
  }

  Future<void> _handleNotificationTap(Map<String, dynamic> n) async {
    final notifId = n['id'] as int;
    final isRead = n['is_read'] as bool? ?? false;

    if (!isRead) {
      try {
        await NotificationApiService.markAsRead(notifId);
        setState(() {
          n['is_read'] = true;
          _unreadCount = (_unreadCount - 1).clamp(0, 999);
        });
      } catch (_) {}
    }
  }

  @override
  Widget build(BuildContext context) {
    var filtered = _notifications;
    if (_selectedFilter == 'Unread') {
      filtered = _notifications.where((n) => n['is_read'] == false).toList();
    } else if (_selectedFilter == 'Read') {
      filtered = _notifications.where((n) => n['is_read'] == true).toList();
    }

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      appBar: AppBar(
        backgroundColor: AppColors.darkBackground,
        elevation: 0,
        title: Row(
          children: [
            const Text('Notifications', style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
            if (_unreadCount > 0) ...[
              const SizedBox(width: 8),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(
                  color: AppColors.highRisk,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Text(
                  '$_unreadCount New',
                  style: const TextStyle(color: Colors.white, fontSize: 11, fontWeight: FontWeight.bold),
                ),
              ),
            ],
          ],
        ),
        actions: [
          if (_notifications.any((n) => n['is_read'] == false))
            TextButton(
              onPressed: _markAllRead,
              child: const Text('Mark All Read', style: TextStyle(color: AppColors.cyan, fontSize: 12, fontWeight: FontWeight.bold)),
            ),
        ],
        iconTheme: const IconThemeData(color: Colors.white),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator(color: AppColors.cyan))
          : Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              child: Column(
                children: [
                  // Filter Chips
                  Row(
                    children: ['All', 'Unread', 'Read'].map((filter) {
                      final isSelected = _selectedFilter == filter;
                      return Padding(
                        padding: const EdgeInsets.only(right: 8),
                        child: ChoiceChip(
                          label: Text(filter),
                          selected: isSelected,
                          onSelected: (_) {
                            setState(() => _selectedFilter = filter);
                          },
                          selectedColor: AppColors.cyan,
                          backgroundColor: AppColors.darkSurface,
                          showCheckmark: false,
                          labelStyle: TextStyle(
                            color: isSelected ? AppColors.darkBackground : AppColors.textSecondary,
                            fontWeight: isSelected ? FontWeight.bold : FontWeight.w500,
                            fontSize: 12,
                          ),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(10),
                            side: BorderSide(color: isSelected ? AppColors.cyan : AppColors.darkBorder),
                          ),
                        ),
                      );
                    }).toList(),
                  ),

                  const SizedBox(height: 16),

                  // Notification List
                  Expanded(
                    child: filtered.isEmpty
                        ? const Center(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.notifications_off_rounded, size: 48, color: AppColors.textMuted),
                                SizedBox(height: 12),
                                Text('No notifications to display.', style: TextStyle(color: AppColors.textSecondary)),
                              ],
                            ),
                          )
                        : ListView.builder(
                            itemCount: filtered.length,
                            itemBuilder: (ctx, idx) {
                              final item = filtered[idx];
                              final isRead = item['is_read'] as bool? ?? false;
                              final title = item['title'] ?? 'System Alert';
                              final message = item['message'] ?? 'Notification alert details';
                              final dateStr = item['created_at'] ?? 'Just now';

                              return Padding(
                                padding: const EdgeInsets.only(bottom: 10),
                                child: FinGuardCard(
                                  backgroundColor: isRead ? AppColors.darkSurface : AppColors.darkCardHover,
                                  borderColor: isRead ? AppColors.darkBorder : AppColors.cyan.withValues(alpha: 0.3),
                                  onTap: () => _handleNotificationTap(item),
                                  child: Row(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Container(
                                        padding: const EdgeInsets.all(10),
                                        decoration: BoxDecoration(
                                          color: isRead
                                              ? AppColors.primary.withValues(alpha: 0.15)
                                              : AppColors.cyan.withValues(alpha: 0.2),
                                          shape: BoxShape.circle,
                                        ),
                                        child: Icon(
                                          isRead ? Icons.notifications_none_rounded : Icons.notifications_active_rounded,
                                          color: isRead ? AppColors.textSecondary : AppColors.cyan,
                                          size: 18,
                                        ),
                                      ),
                                      const SizedBox(width: 12),
                                      Expanded(
                                        child: Column(
                                          crossAxisAlignment: CrossAxisAlignment.start,
                                          children: [
                                            Row(
                                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                              children: [
                                                Expanded(
                                                  child: Text(
                                                    title,
                                                    style: TextStyle(
                                                      color: Colors.white,
                                                      fontSize: 14,
                                                      fontWeight: isRead ? FontWeight.w600 : FontWeight.bold,
                                                    ),
                                                  ),
                                                ),
                                                if (!isRead)
                                                  Container(
                                                    width: 8,
                                                    height: 8,
                                                    decoration: const BoxDecoration(
                                                      color: AppColors.cyan,
                                                      shape: BoxShape.circle,
                                                    ),
                                                  ),
                                              ],
                                            ),
                                            const SizedBox(height: 4),
                                            Text(
                                              message,
                                              style: const TextStyle(color: AppColors.textSecondary, fontSize: 12, height: 1.3),
                                            ),
                                            const SizedBox(height: 6),
                                            Text(
                                              dateStr,
                                              style: const TextStyle(color: AppColors.textMuted, fontSize: 10),
                                            ),
                                          ],
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),
                  ),
                ],
              ),
            ),
    );
  }
}
