import 'package:flutter/material.dart';

/// Clean Architecture Analytics Data Models for FinGuard Mobile Dashboards (Phase 10)

class DashboardSummaryModel {
  final int totalDocuments;
  final int processedDocuments;
  final int pendingDocuments;
  final int verifiedDocuments;
  final int highRiskDocuments;
  final int overdueSubmissions;
  final int auditReports;
  final int blockchainVerified;
  final String dateRange;

  DashboardSummaryModel({
    required this.totalDocuments,
    required this.processedDocuments,
    required this.pendingDocuments,
    required this.verifiedDocuments,
    required this.highRiskDocuments,
    required this.overdueSubmissions,
    required this.auditReports,
    required this.blockchainVerified,
    required this.dateRange,
  });

  factory DashboardSummaryModel.fromJson(Map<String, dynamic> json) {
    return DashboardSummaryModel(
      totalDocuments: json['total_documents'] ?? 0,
      processedDocuments: json['processed_documents'] ?? 0,
      pendingDocuments: json['pending_documents'] ?? 0,
      verifiedDocuments: json['verified_documents'] ?? 0,
      highRiskDocuments: json['high_risk_documents'] ?? 0,
      overdueSubmissions: json['overdue_submissions'] ?? 0,
      auditReports: json['audit_reports'] ?? 0,
      blockchainVerified: json['blockchain_verified'] ?? 0,
      dateRange: json['date_range'] ?? 'all',
    );
  }
}

class RiskDistributionModel {
  final int low;
  final int medium;
  final int high;
  final int total;
  final double lowPct;
  final double mediumPct;
  final double highPct;

  RiskDistributionModel({
    required this.low,
    required this.medium,
    required this.high,
    required this.total,
    required this.lowPct,
    required this.mediumPct,
    required this.highPct,
  });

  factory RiskDistributionModel.fromJson(Map<String, dynamic> json) {
    return RiskDistributionModel(
      low: json['low'] ?? 0,
      medium: json['medium'] ?? 0,
      high: json['high'] ?? 0,
      total: json['total'] ?? 0,
      lowPct: (json['low_pct'] ?? 0.0).toDouble(),
      mediumPct: (json['medium_pct'] ?? 0.0).toDouble(),
      highPct: (json['high_pct'] ?? 0.0).toDouble(),
    );
  }
}

class AnomalySummaryModel {
  final int totalAnalyzed;
  final int anomaliesDetected;
  final int normalRecords;
  final int duplicateInvoices;
  final int taxInconsistencies;

  AnomalySummaryModel({
    required this.totalAnalyzed,
    required this.anomaliesDetected,
    required this.normalRecords,
    required this.duplicateInvoices,
    required this.taxInconsistencies,
  });

  factory AnomalySummaryModel.fromJson(Map<String, dynamic> json) {
    return AnomalySummaryModel(
      totalAnalyzed: json['total_analyzed'] ?? 0,
      anomaliesDetected: json['anomalies_detected'] ?? 0,
      normalRecords: json['normal_records'] ?? 0,
      duplicateInvoices: json['duplicate_invoices'] ?? 0,
      taxInconsistencies: json['tax_inconsistencies'] ?? 0,
    );
  }
}

class BlockchainAnalyticsModel {
  final int totalDocuments;
  final int registered;
  final int verified;
  final int tampered;
  final int pendingVerification;
  final double verifiedPct;

  BlockchainAnalyticsModel({
    required this.totalDocuments,
    required this.registered,
    required this.verified,
    required this.tampered,
    required this.pendingVerification,
    required this.verifiedPct,
  });

  factory BlockchainAnalyticsModel.fromJson(Map<String, dynamic> json) {
    return BlockchainAnalyticsModel(
      totalDocuments: json['total_documents'] ?? 0,
      registered: json['registered'] ?? 0,
      verified: json['verified'] ?? 0,
      tampered: json['tampered'] ?? 0,
      pendingVerification: json['pending_verification'] ?? 0,
      verifiedPct: (json['verified_pct'] ?? 0.0).toDouble(),
    );
  }
}

class AuditorDashboardSummaryModel {
  final int totalAssigned;
  final int pendingReviews;
  final int reviewedDocuments;
  final int highRiskDocuments;
  final int tamperedDocuments;
  final int requiringAttention;

  AuditorDashboardSummaryModel({
    required this.totalAssigned,
    required this.pendingReviews,
    required this.reviewedDocuments,
    required this.highRiskDocuments,
    required this.tamperedDocuments,
    required this.requiringAttention,
  });

  factory AuditorDashboardSummaryModel.fromJson(Map<String, dynamic> json) {
    return AuditorDashboardSummaryModel(
      totalAssigned: json['total_assigned'] ?? 0,
      pendingReviews: json['pending_reviews'] ?? 0,
      reviewedDocuments: json['reviewed_documents'] ?? 0,
      highRiskDocuments: json['high_risk_documents'] ?? 0,
      tamperedDocuments: json['tampered_documents'] ?? 0,
      requiringAttention: json['requiring_attention'] ?? 0,
    );
  }
}

class PriorityDocumentModel {
  final int documentId;
  final String documentTitle;
  final int? companyId;
  final String companyName;
  final String status;
  final String riskLevel;
  final double riskScore;
  final String blockchainStatus;
  final String auditResult;
  final int priorityRank;
  final String urgencyLabel;
  final DateTime? createdAt;

  PriorityDocumentModel({
    required this.documentId,
    required this.documentTitle,
    this.companyId,
    required this.companyName,
    required this.status,
    required this.riskLevel,
    required this.riskScore,
    required this.blockchainStatus,
    required this.auditResult,
    required this.priorityRank,
    required this.urgencyLabel,
    this.createdAt,
  });

  factory PriorityDocumentModel.fromJson(Map<String, dynamic> json) {
    return PriorityDocumentModel(
      documentId: json['document_id'] ?? 0,
      documentTitle: json['document_title'] ?? 'Document',
      companyId: json['company_id'],
      companyName: json['company_name'] ?? 'N/A',
      status: json['status'] ?? 'Pending',
      riskLevel: json['risk_level'] ?? 'LOW',
      riskScore: (json['risk_score'] ?? 0.0).toDouble(),
      blockchainStatus: json['blockchain_status'] ?? 'Pending',
      auditResult: json['audit_result'] ?? 'PENDING',
      priorityRank: json['priority_rank'] ?? 5,
      urgencyLabel: json['urgency_label'] ?? 'LOW',
      createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at']) : null,
    );
  }

  Color get urgencyColor {
    switch (priorityRank) {
      case 1: // TAMPERED
        return const Color(0xFFEF4444);
      case 2: // HIGH RISK
        return const Color(0xFFF97316);
      case 3: // NEEDS REVIEW
        return const Color(0xFFF59E0B);
      case 4: // MEDIUM RISK
        return const Color(0xFF3B82F6);
      case 5: // LOW RISK
      default:
        return const Color(0xFF10B981);
    }
  }
}
