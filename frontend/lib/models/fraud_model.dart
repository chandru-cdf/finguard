import 'package:flutter/material.dart';

/// Clean Architecture Data Model for FinGuard Fraud & Anomaly Result
class FraudResultModel {
  final int id;
  final int documentId;
  final double anomalyScore;
  final double riskScore;
  final String riskLevel; // 'Low', 'Medium', 'High'
  final String fraudStatus; // 'Normal', 'Suspicious', 'High Risk'
  final bool isDuplicate;
  final bool duplicateFlag;
  final int? duplicateOfDocumentId;
  final bool taxMismatchFlag;
  final List<String> fraudReasons;
  final String modelVersion;
  final DateTime? createdAt;
  final String? documentTitle;

  FraudResultModel({
    required this.id,
    required this.documentId,
    required this.anomalyScore,
    required this.riskScore,
    required this.riskLevel,
    required this.fraudStatus,
    required this.isDuplicate,
    required this.duplicateFlag,
    this.duplicateOfDocumentId,
    required this.taxMismatchFlag,
    required this.fraudReasons,
    required this.modelVersion,
    this.createdAt,
    this.documentTitle,
  });

  factory FraudResultModel.fromJson(Map<String, dynamic> json) {
    List<String> reasons = [];
    final rawReasons = json['fraud_reasons'] ?? json['anomaly_reasons'];
    if (rawReasons is List) {
      reasons = rawReasons.map((e) => e.toString()).toList();
    }

    final rawAnomalyScore = json['anomaly_score'] != null ? double.parse(json['anomaly_score'].toString()) : 0.0;
    final rawRiskScore = json['risk_score'] != null ? double.parse(json['risk_score'].toString()) : (rawAnomalyScore * 100.0);

    return FraudResultModel(
      id: json['id'] is int ? json['id'] : int.parse((json['id'] ?? 0).toString()),
      documentId: json['document_id'] is int ? json['document_id'] : int.parse((json['document_id'] ?? 0).toString()),
      anomalyScore: rawAnomalyScore,
      riskScore: rawRiskScore,
      riskLevel: json['risk_level'] ?? 'Low',
      fraudStatus: json['fraud_status'] ?? (rawRiskScore >= 71 ? 'High Risk' : (rawRiskScore >= 31 ? 'Suspicious' : 'Normal')),
      isDuplicate: json['is_duplicate'] == true || json['duplicate_flag'] == true,
      duplicateFlag: json['duplicate_flag'] == true || json['is_duplicate'] == true,
      duplicateOfDocumentId: json['duplicate_of_document_id'] != null ? int.tryParse(json['duplicate_of_document_id'].toString()) : null,
      taxMismatchFlag: json['tax_mismatch_flag'] == true,
      fraudReasons: reasons,
      modelVersion: json['model_version'] ?? 'v1.0-IsolationForest',
      createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at']) : null,
      documentTitle: json['document_title'] ?? json['title'],
    );
  }

  /// Composite Risk Score integer rounded (0-100)
  int get riskPercentage => riskScore.round().clamp(0, 100);

  /// Badge color for risk level
  Color get riskColor {
    switch (riskLevel.toLowerCase()) {
      case 'high':
        return const Color(0xFFEF4444); // Red
      case 'medium':
        return const Color(0xFFF59E0B); // Amber
      case 'low':
      default:
        return const Color(0xFF10B981); // Emerald
    }
  }
}
