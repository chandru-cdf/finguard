import 'package:flutter/material.dart';
import '../theme/colors.dart';

/// Clean Architecture Model for FinGuard Compliance Schedules & Submissions
class ComplianceScheduleModel {
  final int id;
  final int companyId;
  final String? companyName;
  final String title;
  final String? description;
  final String submissionType;
  final DateTime deadline;
  final DateTime reminderDate;
  final String status;
  final double penaltyAmount;
  final String penaltyType;
  final double calculatedPenalty;
  final String penaltyDisclaimer;
  final int? documentId;
  final String? documentName;
  final DateTime? submittedAt;
  final int daysRemaining;
  final int daysOverdue;

  ComplianceScheduleModel({
    required this.id,
    required this.companyId,
    this.companyName,
    required this.title,
    this.description,
    required this.submissionType,
    required this.deadline,
    required this.reminderDate,
    required this.status,
    required this.penaltyAmount,
    required this.penaltyType,
    required this.calculatedPenalty,
    required this.penaltyDisclaimer,
    this.documentId,
    this.documentName,
    this.submittedAt,
    required this.daysRemaining,
    required this.daysOverdue,
  });

  factory ComplianceScheduleModel.fromJson(Map<String, dynamic> json) {
    return ComplianceScheduleModel(
      id: json['id'] is int ? json['id'] : int.parse((json['id'] ?? 0).toString()),
      companyId: json['company_id'] is int ? json['company_id'] : int.parse((json['company_id'] ?? 0).toString()),
      companyName: json['company_name'],
      title: json['title'] ?? 'Compliance Deadline',
      description: json['description'],
      submissionType: json['submission_type'] ?? 'Quarterly Financials',
      deadline: json['deadline'] != null ? DateTime.parse(json['deadline']) : DateTime.now(),
      reminderDate: json['reminder_date'] != null ? DateTime.parse(json['reminder_date']) : DateTime.now(),
      status: json['status'] ?? 'Pending',
      penaltyAmount: (json['penalty_amount'] ?? 0.0).toDouble(),
      penaltyType: json['penalty_type'] ?? 'None',
      calculatedPenalty: (json['calculated_penalty'] ?? 0.0).toDouble(),
      penaltyDisclaimer: json['penalty_disclaimer'] ?? 'System-configured penalty',
      documentId: json['document_id'] != null ? int.tryParse(json['document_id'].toString()) : null,
      documentName: json['document_name'],
      submittedAt: json['submitted_at'] != null ? DateTime.tryParse(json['submitted_at']) : null,
      daysRemaining: json['days_remaining'] ?? 0,
      daysOverdue: json['days_overdue'] ?? 0,
    );
  }

  Color get statusColor {
    switch (status) {
      case 'Completed':
        return AppColors.success;
      case 'Reminder Sent':
        return const Color(0xFFF59E0B);
      case 'Overdue':
        return AppColors.error;
      case 'Late Submission':
        return const Color(0xFFEF4444);
      case 'Pending':
      default:
        return AppColors.primary;
    }
  }

  IconData get statusIcon {
    switch (status) {
      case 'Completed':
        return Icons.check_circle_rounded;
      case 'Reminder Sent':
        return Icons.notifications_active_rounded;
      case 'Overdue':
        return Icons.warning_amber_rounded;
      case 'Late Submission':
        return Icons.history_rounded;
      case 'Pending':
      default:
        return Icons.hourglass_top_rounded;
    }
  }

  String get formattedDeadline {
    return '${deadline.day.toString().padLeft(2, '0')}/${deadline.month.toString().padLeft(2, '0')}/${deadline.year}';
  }

  String get formattedReminderDate {
    return '${reminderDate.day.toString().padLeft(2, '0')}/${reminderDate.month.toString().padLeft(2, '0')}/${reminderDate.year}';
  }
}
