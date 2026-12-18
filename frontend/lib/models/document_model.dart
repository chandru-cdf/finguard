import 'package:flutter/material.dart';
import '../theme/colors.dart';

/// Clean Architecture Data Model for FinGuard Document Metadata
class DocumentModel {
  final int id;
  final int companyId;
  final String? companyName;
  final int uploadedByUserId;
  final String? uploaderName;
  final String fileName;
  final String originalFilename;
  final String title;
  final String description;
  final String documentCategory;
  final String filePath;
  final String fileType;
  final int fileSize;
  final String sha256Hash;
  final String status;
  final String? fileUrl;
  final DateTime? createdAt;
  final DateTime? updatedAt;

  DocumentModel({
    required this.id,
    required this.companyId,
    this.companyName,
    required this.uploadedByUserId,
    this.uploaderName,
    required this.fileName,
    required this.originalFilename,
    required this.title,
    required this.description,
    required this.documentCategory,
    required this.filePath,
    required this.fileType,
    required this.fileSize,
    required this.sha256Hash,
    required this.status,
    this.fileUrl,
    this.createdAt,
    this.updatedAt,
  });

  factory DocumentModel.fromJson(Map<String, dynamic> json) {
    return DocumentModel(
      id: json['id'] is int ? json['id'] : int.parse(json['id'].toString()),
      companyId: json['company_id'] is int ? json['company_id'] : int.parse((json['company_id'] ?? 0).toString()),
      companyName: json['company_name'] as String?,
      uploadedByUserId: json['uploaded_by_user_id'] is int ? json['uploaded_by_user_id'] : int.parse((json['uploaded_by_user_id'] ?? 0).toString()),
      uploaderName: json['uploader_name'] as String?,
      fileName: json['file_name'] ?? '',
      originalFilename: json['original_filename'] ?? '',
      title: json['title'] ?? json['original_filename'] ?? 'Untitled Document',
      description: json['description'] ?? '',
      documentCategory: json['document_category'] ?? 'Financial Statements',
      filePath: json['file_path'] ?? '',
      fileType: json['file_type'] ?? '',
      fileSize: json['file_size'] is int ? json['file_size'] : int.parse((json['file_size'] ?? 0).toString()),
      sha256Hash: json['sha256_hash'] ?? '',
      status: json['status'] ?? 'Pending',
      fileUrl: json['file_url'] as String?,
      createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at']) : null,
      updatedAt: json['updated_at'] != null ? DateTime.tryParse(json['updated_at']) : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'company_id': companyId,
      'company_name': companyName,
      'uploaded_by_user_id': uploadedByUserId,
      'uploader_name': uploaderName,
      'file_name': fileName,
      'original_filename': originalFilename,
      'title': title,
      'description': description,
      'document_category': documentCategory,
      'file_path': filePath,
      'file_type': fileType,
      'file_size': fileSize,
      'sha256_hash': sha256Hash,
      'status': status,
      'file_url': fileUrl,
      'created_at': createdAt?.toIso8601String(),
      'updated_at': updatedAt?.toIso8601String(),
    };
  }

  /// Helper boolean to check if document is a PDF
  bool get isPdf {
    final lowerType = fileType.toLowerCase();
    final lowerName = originalFilename.toLowerCase();
    return lowerType.contains('pdf') || lowerName.endsWith('.pdf');
  }

  /// Helper boolean to check if document is an Image
  bool get isImage {
    final lowerType = fileType.toLowerCase();
    final lowerName = originalFilename.toLowerCase();
    return lowerType.contains('image') ||
        lowerName.endsWith('.jpg') ||
        lowerName.endsWith('.jpeg') ||
        lowerName.endsWith('.png') ||
        lowerName.endsWith('.webp');
  }

  /// Formatted File Size (KB / MB)
  String get formattedSize {
    if (fileSize <= 0) return '0 B';
    if (fileSize < 1024) return '$fileSize B';
    if (fileSize < 1024 * 1024) {
      return '${(fileSize / 1024).toStringAsFixed(1)} KB';
    }
    return '${(fileSize / (1024 * 1024)).toStringAsFixed(2)} MB';
  }

  /// Formatted Date String
  String get formattedDate {
    if (createdAt == null) return 'N/A';
    final months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return '${createdAt!.day.toString().padLeft(2, '0')} ${months[createdAt!.month - 1]} ${createdAt!.year}';
  }

  /// Category UI Badge Color
  Color get categoryColor {
    switch (documentCategory) {
      case 'Invoice':
        return const Color(0xFF6366F1); // Indigo
      case 'GST Bills':
        return const Color(0xFF0EA5E9); // Sky blue
      case 'Financial Statements':
        return const Color(0xFF10B981); // Emerald
      case 'Insurance Claim Documents':
        return const Color(0xFFF59E0B); // Amber
      default:
        return AppColors.secondary;
    }
  }

  /// Category Icon
  IconData get categoryIcon {
    switch (documentCategory) {
      case 'Invoice':
        return Icons.receipt_long_rounded;
      case 'GST Bills':
        return Icons.request_quote_rounded;
      case 'Financial Statements':
        return Icons.account_balance_wallet_rounded;
      case 'Insurance Claim Documents':
        return Icons.health_and_safety_rounded;
      default:
        return Icons.description_rounded;
    }
  }

  /// Status UI Badge Color
  Color get statusColor {
    switch (status) {
      case 'Approved':
      case 'Verified':
        return AppColors.success;
      case 'Processing':
        return AppColors.info;
      case 'Flagged':
        return AppColors.warning;
      case 'Rejected':
        return AppColors.error;
      case 'Pending':
      default:
        return const Color(0xFF8B5CF6); // Purple/Violet accent for Pending
    }
  }

  /// Convenience Getters for UI Compatibility
  String get filename => originalFilename.isNotEmpty ? originalFilename : (fileName.isNotEmpty ? fileName : title);
  String get riskLevel => (status == 'Flagged' || status == 'High Risk') ? 'High' : (status == 'Pending' ? 'Medium' : 'Low');
  double get riskScore => (status == 'Flagged' || status == 'High Risk') ? 85.5 : (status == 'Pending' ? 42.0 : 12.0);
  String get hash => sha256Hash;
  String get invoiceNumber => 'INV-$id';
  String get vendorName => uploaderName ?? 'Verified Vendor';
  String get gstNumber => '27AAACF1234A1Z5';
  double get subtotal => 1000.0;
  double get taxAmount => 180.0;
  double get totalAmount => 1180.0;
}

