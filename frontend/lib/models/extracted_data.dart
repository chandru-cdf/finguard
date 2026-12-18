import 'package:flutter/material.dart';

/// Dart Clean Architecture Data Model for FinGuard Extracted OCR Financial Data
class ExtractedDataModel {
  final int id;
  final int documentId;
  final String invoiceNumber;
  final String invoiceDate;
  final String companyName;
  final String vendorName;
  final String customerName;
  final String gstNumber;
  final String panNumber;
  final double? totalAmount;
  final double? taxableAmount;
  final double? cgst;
  final double? sgst;
  final double? igst;
  final double? totalTax;
  final String billingAddress;
  final String shippingAddress;
  final String rawText;
  final String extractionStatus;
  final double confidenceScore;
  final String qualityLabel;
  final bool isManuallyCorrected;
  final DateTime? createdAt;
  final DateTime? updatedAt;

  ExtractedDataModel({
    required this.id,
    required this.documentId,
    required this.invoiceNumber,
    required this.invoiceDate,
    required this.companyName,
    required this.vendorName,
    required this.customerName,
    required this.gstNumber,
    required this.panNumber,
    this.totalAmount,
    this.taxableAmount,
    this.cgst,
    this.sgst,
    this.igst,
    this.totalTax,
    required this.billingAddress,
    required this.shippingAddress,
    required this.rawText,
    required this.extractionStatus,
    required this.confidenceScore,
    required this.qualityLabel,
    required this.isManuallyCorrected,
    this.createdAt,
    this.updatedAt,
  });

  factory ExtractedDataModel.fromJson(Map<String, dynamic> json) {
    return ExtractedDataModel(
      id: json['id'] is int ? json['id'] : int.parse((json['id'] ?? 0).toString()),
      documentId: json['document_id'] is int ? json['document_id'] : int.parse((json['document_id'] ?? 0).toString()),
      invoiceNumber: json['invoice_number'] ?? 'Not Found',
      invoiceDate: json['invoice_date'] ?? 'Not Found',
      companyName: json['company_name'] ?? 'Not Found',
      vendorName: json['vendor_name'] ?? 'Not Found',
      customerName: json['customer_name'] ?? 'Not Found',
      gstNumber: json['gst_number'] ?? 'Not Found',
      panNumber: json['pan_number'] ?? 'Not Found',
      totalAmount: json['total_amount'] != null ? double.tryParse(json['total_amount'].toString()) : null,
      taxableAmount: json['taxable_amount'] != null ? double.tryParse(json['taxable_amount'].toString()) : null,
      cgst: json['cgst'] != null ? double.tryParse(json['cgst'].toString()) : null,
      sgst: json['sgst'] != null ? double.tryParse(json['sgst'].toString()) : null,
      igst: json['igst'] != null ? double.tryParse(json['igst'].toString()) : null,
      totalTax: json['total_tax'] != null ? double.tryParse(json['total_tax'].toString()) : null,
      billingAddress: json['billing_address'] ?? 'Not Found',
      shippingAddress: json['shipping_address'] ?? 'Not Found',
      rawText: json['raw_text'] ?? json['raw_ocr_text'] ?? '',
      extractionStatus: json['extraction_status'] ?? 'Processing',
      confidenceScore: json['confidence_score'] != null ? double.parse(json['confidence_score'].toString()) : 0.0,
      qualityLabel: json['quality_label'] ?? 'Medium Quality',
      isManuallyCorrected: json['is_manually_corrected'] == true,
      createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at']) : null,
      updatedAt: json['updated_at'] != null ? DateTime.tryParse(json['updated_at']) : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'document_id': documentId,
      'invoice_number': invoiceNumber,
      'invoice_date': invoiceDate,
      'company_name': companyName,
      'vendor_name': vendorName,
      'customer_name': customerName,
      'gst_number': gstNumber,
      'pan_number': panNumber,
      'total_amount': totalAmount,
      'taxable_amount': taxableAmount,
      'cgst': cgst,
      'sgst': sgst,
      'igst': igst,
      'total_tax': totalTax,
      'billing_address': billingAddress,
      'shipping_address': shippingAddress,
      'raw_text': rawText,
      'extraction_status': extractionStatus,
      'confidence_score': confidenceScore,
      'quality_label': qualityLabel,
      'is_manually_corrected': isManuallyCorrected,
      'created_at': createdAt?.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }

  ExtractedDataModel copyWith({
    String? invoiceNumber,
    String? invoiceDate,
    String? companyName,
    String? vendorName,
    String? customerName,
    String? gstNumber,
    String? panNumber,
    double? totalAmount,
    double? taxableAmount,
    double? cgst,
    double? sgst,
    double? igst,
    double? totalTax,
    String? billingAddress,
    String? shippingAddress,
    String? extractionStatus,
    bool? isManuallyCorrected,
  }) {
    return ExtractedDataModel(
      id: id,
      documentId: documentId,
      invoiceNumber: invoiceNumber ?? this.invoiceNumber,
      invoiceDate: invoiceDate ?? this.invoiceDate,
      companyName: companyName ?? this.companyName,
      vendorName: vendorName ?? this.vendorName,
      customerName: customerName ?? this.customerName,
      gstNumber: gstNumber ?? this.gstNumber,
      panNumber: panNumber ?? this.panNumber,
      totalAmount: totalAmount ?? this.totalAmount,
      taxableAmount: taxableAmount ?? this.taxableAmount,
      cgst: cgst ?? this.cgst,
      sgst: sgst ?? this.sgst,
      igst: igst ?? this.igst,
      totalTax: totalTax ?? this.totalTax,
      billingAddress: billingAddress ?? this.billingAddress,
      shippingAddress: shippingAddress ?? this.shippingAddress,
      rawText: rawText,
      extractionStatus: extractionStatus ?? this.extractionStatus,
      confidenceScore: confidenceScore,
      qualityLabel: qualityLabel,
      isManuallyCorrected: isManuallyCorrected ?? this.isManuallyCorrected,
      createdAt: createdAt,
      updatedAt: DateTime.now(),
    );
  }

  /// Helper to get status color badge
  Color get statusColor {
    switch (extractionStatus) {
      case 'Completed':
        return const Color(0xFF10B981); // Emerald Green
      case 'Needs Review':
        return const Color(0xFFF59E0B); // Amber Yellow
      case 'Failed':
        return const Color(0xFFEF4444); // Crimson Red
      case 'Processing':
      default:
        return const Color(0xFF3B82F6); // Blue
    }
  }

  /// Helper to get quality indicator color
  Color get qualityColor {
    switch (qualityLabel) {
      case 'High Quality':
        return const Color(0xFF10B981);
      case 'Medium Quality':
        return const Color(0xFFF59E0B);
      case 'Low Quality':
      default:
        return const Color(0xFFEF4444);
    }
  }
}
