import 'package:flutter/material.dart';
import '../theme/colors.dart';

/// Data Model for Phase 8 Document Tampering & Forgery Detection Result
class TamperingResult {
  final int id;
  final int documentId;
  final int tamperingScore; // 0 to 100
  final String tamperingStatus; // 'Low Suspicion', 'Suspicious', 'High Suspicion', 'Needs Manual Review'
  final List<String> detectedIndicators;
  final String analysisSummary;
  final DateTime? analyzedAt;

  TamperingResult({
    required this.id,
    required this.documentId,
    required this.tamperingScore,
    required this.tamperingStatus,
    required this.detectedIndicators,
    required this.analysisSummary,
    this.analyzedAt,
  });

  factory TamperingResult.fromJson(Map<String, dynamic> json) {
    List<String> indicators = [];
    if (json['detected_indicators'] is List) {
      indicators = (json['detected_indicators'] as List).map((e) => e.toString()).toList();
    }

    return TamperingResult(
      id: json['id'] is int ? json['id'] : int.tryParse(json['id']?.toString() ?? '0') ?? 0,
      documentId: json['document_id'] is int ? json['document_id'] : int.tryParse(json['document_id']?.toString() ?? '0') ?? 0,
      tamperingScore: json['tampering_score'] is int
          ? json['tampering_score']
          : int.tryParse(json['tampering_score']?.toString() ?? '0') ?? 0,
      tamperingStatus: json['tampering_status'] ?? 'Low Suspicion',
      detectedIndicators: indicators,
      analysisSummary: json['analysis_summary'] ?? '',
      analyzedAt: json['analyzed_at'] != null ? DateTime.tryParse(json['analyzed_at'].toString()) : null,
    );
  }

  /// Color coding based on specification:
  /// Green -> Low Suspicion
  /// Amber -> Suspicious / Needs Manual Review
  /// Red -> High Suspicion
  Color get statusColor {
    switch (tamperingStatus) {
      case 'Low Suspicion':
        return AppColors.success;
      case 'High Suspicion':
        return AppColors.error;
      case 'Suspicious':
      case 'Needs Manual Review':
      default:
        return AppColors.warning;
    }
  }

  /// Status Icon
  IconData get statusIcon {
    switch (tamperingStatus) {
      case 'Low Suspicion':
        return Icons.verified_rounded;
      case 'High Suspicion':
        return Icons.security_update_warning_rounded;
      case 'Suspicious':
      case 'Needs Manual Review':
      default:
        return Icons.find_in_page_rounded;
    }
  }

  bool get isTampered => tamperingScore > 40 || tamperingStatus == 'High Suspicion';
  bool get blockchainVerified => tamperingScore <= 40;
}

