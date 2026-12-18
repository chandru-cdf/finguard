import 'package:flutter/material.dart';
import '../theme/colors.dart';

/// Data Model for Phase 7 Tax Compliance & GST Validation Result
class TaxComplianceResult {
  final int id;
  final int documentId;
  final String? gstNumber;
  final String gstStatus; // 'Valid Format', 'Invalid Format', 'Missing GST', 'Needs Verification'
  final double? taxableAmount;
  final double? cgst;
  final double? sgst;
  final double? igst;
  final double? totalTax;
  final double? invoiceTotal;
  final String taxCalculationStatus; // 'Correct', 'Incorrect', 'Missing Amounts'
  final String complianceStatus; // 'COMPLIANT', 'NON-COMPLIANT', 'NEEDS REVIEW'
  final String complianceReason;
  final DateTime? validatedAt;

  TaxComplianceResult({
    required this.id,
    required this.documentId,
    this.gstNumber,
    required this.gstStatus,
    this.taxableAmount,
    this.cgst,
    this.sgst,
    this.igst,
    this.totalTax,
    this.invoiceTotal,
    required this.taxCalculationStatus,
    required this.complianceStatus,
    required this.complianceReason,
    this.validatedAt,
  });

  factory TaxComplianceResult.fromJson(Map<String, dynamic> json) {
    return TaxComplianceResult(
      id: json['id'] is int ? json['id'] : int.tryParse(json['id']?.toString() ?? '0') ?? 0,
      documentId: json['document_id'] is int ? json['document_id'] : int.tryParse(json['document_id']?.toString() ?? '0') ?? 0,
      gstNumber: json['gst_number'],
      gstStatus: json['gst_status'] ?? 'Missing GST',
      taxableAmount: json['taxable_amount'] != null ? double.tryParse(json['taxable_amount'].toString()) : null,
      cgst: json['cgst'] != null ? double.tryParse(json['cgst'].toString()) : null,
      sgst: json['sgst'] != null ? double.tryParse(json['sgst'].toString()) : null,
      igst: json['igst'] != null ? double.tryParse(json['igst'].toString()) : null,
      totalTax: json['total_tax'] != null ? double.tryParse(json['total_tax'].toString()) : null,
      invoiceTotal: json['invoice_total'] != null ? double.tryParse(json['invoice_total'].toString()) : null,
      taxCalculationStatus: json['tax_calculation_status'] ?? 'Missing Amounts',
      complianceStatus: json['compliance_status'] ?? 'NEEDS REVIEW',
      complianceReason: json['compliance_reason'] ?? '',
      validatedAt: json['validated_at'] != null ? DateTime.tryParse(json['validated_at'].toString()) : null,
    );
  }

  /// Color coding for compliance status
  Color get statusColor {
    switch (complianceStatus.toUpperCase()) {
      case 'COMPLIANT':
        return AppColors.success;
      case 'NON-COMPLIANT':
        return AppColors.error;
      case 'NEEDS REVIEW':
      default:
        return AppColors.warning;
    }
  }

  /// Icon for compliance status
  IconData get statusIcon {
    switch (complianceStatus.toUpperCase()) {
      case 'COMPLIANT':
        return Icons.verified_user_rounded;
      case 'NON-COMPLIANT':
        return Icons.gavel_rounded;
      case 'NEEDS REVIEW':
      default:
        return Icons.rate_review_rounded;
    }
  }

  /// Color coding for GST status
  Color get gstStatusColor {
    switch (gstStatus) {
      case 'Valid Format':
        return AppColors.success;
      case 'Invalid Format':
        return AppColors.error;
      case 'Missing GST':
      case 'Needs Verification':
      default:
        return AppColors.warning;
    }
  }
}
