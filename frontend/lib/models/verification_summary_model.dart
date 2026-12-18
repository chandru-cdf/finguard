import 'package:flutter/material.dart';
import '../theme/colors.dart';
import 'tax_compliance_model.dart';
import 'tampering_model.dart';
import 'fraud_model.dart';

/// Aggregated Verification Summary Model combining OCR, Tax, Fraud & Integrity
class VerificationSummaryModel {
  final int documentId;
  final String overallStatus; // "Compliant & Verified" or "Needs Auditor Review"
  final bool requiresManualReview;
  final String ocrStatus;
  final TaxComplianceResult? taxCompliance;
  final FraudResultModel? fraudDetection;
  final TamperingResult? documentIntegrity;

  VerificationSummaryModel({
    required this.documentId,
    required this.overallStatus,
    required this.requiresManualReview,
    required this.ocrStatus,
    this.taxCompliance,
    this.fraudDetection,
    this.documentIntegrity,
  });

  factory VerificationSummaryModel.fromJson(Map<String, dynamic> json) {
    return VerificationSummaryModel(
      documentId: json['document_id'] is int ? json['document_id'] : int.tryParse(json['document_id']?.toString() ?? '0') ?? 0,
      overallStatus: json['overall_status'] ?? 'Needs Auditor Review',
      requiresManualReview: json['requires_manual_review'] ?? true,
      ocrStatus: json['ocr_status'] ?? 'Completed',
      taxCompliance: json['tax_compliance'] != null ? TaxComplianceResult.fromJson(json['tax_compliance']) : null,
      fraudDetection: json['fraud_detection'] != null ? FraudResultModel.fromJson(json['fraud_detection']) : null,
      documentIntegrity: json['document_integrity'] != null ? TamperingResult.fromJson(json['document_integrity']) : null,
    );
  }

  Color get overallStatusColor {
    return requiresManualReview ? AppColors.warning : AppColors.success;
  }

  IconData get overallStatusIcon {
    return requiresManualReview ? Icons.assignment_late_rounded : Icons.verified_rounded;
  }

  bool get isTampered => documentIntegrity?.isTampered ?? false;
  bool get isBlockchainVerified => documentIntegrity?.blockchainVerified ?? true;
}

