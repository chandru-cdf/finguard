import 'package:flutter/material.dart';
import '../theme/colors.dart';

/// Clean Status & Risk Badge Widget
class StatusBadge extends StatelessWidget {
  final String label;
  final Color? color;
  final IconData? icon;
  final bool isCompact;

  const StatusBadge({
    super.key,
    required this.label,
    this.color,
    this.icon,
    this.isCompact = false,
  });

  factory StatusBadge.fromStatus(String status, {bool isCompact = false}) {
    Color badgeColor;
    IconData statusIcon;

    switch (status.toLowerCase()) {
      case 'verified':
      case 'low':
      case 'low risk':
      case 'active':
      case 'completed':
        badgeColor = AppColors.verified;
        statusIcon = Icons.check_circle_rounded;
        break;
      case 'pending':
      case 'medium':
      case 'medium risk':
      case 'processing':
      case 'in review':
        badgeColor = AppColors.pending;
        statusIcon = Icons.access_time_rounded;
        break;
      case 'high risk':
      case 'high':
      case 'flagged':
      case 'tampered':
      case 'error':
      case 'failed':
      case 'overdue':
        badgeColor = AppColors.highRisk;
        statusIcon = Icons.warning_amber_rounded;
        break;
      default:
        badgeColor = AppColors.cyan;
        statusIcon = Icons.info_outline_rounded;
        break;
    }

    return StatusBadge(
      label: status,
      color: badgeColor,
      icon: statusIcon,
      isCompact: isCompact,
    );
  }

  @override
  Widget build(BuildContext context) {
    final effectiveColor = color ?? AppColors.cyan;
    final padding = isCompact
        ? const EdgeInsets.symmetric(horizontal: 8, vertical: 3)
        : const EdgeInsets.symmetric(horizontal: 10, vertical: 5);

    return Container(
      padding: padding,
      decoration: BoxDecoration(
        color: effectiveColor.withValues(alpha: 0.15),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(
          color: effectiveColor.withValues(alpha: 0.35),
          width: 1,
        ),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (icon != null) ...[
            Icon(icon, size: isCompact ? 11 : 13, color: effectiveColor),
            const SizedBox(width: 4),
          ],
          Text(
            label,
            style: TextStyle(
              color: effectiveColor,
              fontSize: isCompact ? 11 : 12,
              fontWeight: FontWeight.bold,
              letterSpacing: 0.2,
            ),
          ),
        ],
      ),
    );
  }
}
