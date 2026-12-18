import 'package:flutter/material.dart';

/// Clean Architecture Data Model for FinGuard Audit Report (Phase 9)
class AuditReportModel {
  final int id;
  final int documentId;
  final int? companyId;
  final String? companyName;
  final int auditorId;
  final String? auditorName;
  final String? documentTitle;
  final String overallResult; // 'VERIFIED', 'NEEDS REVIEW', 'HIGH RISK', 'TAMPERED', 'INCOMPLETE'
  final String auditStatus; // 'Pending', 'Approved', 'Flagged', 'Rejected', 'Completed'
  final String? auditorNotes;
  final double complianceScore;
  final double riskScore;
  final String riskLevel; // 'LOW', 'MEDIUM', 'HIGH'
  final String? reportFilePath;
  final String? downloadUrl;
  final List<String> observations;
  final List<String> recommendations;
  final Map<String, dynamic> validationResults;
  final DateTime? createdAt;

  AuditReportModel({
    required this.id,
    required this.documentId,
    this.companyId,
    this.companyName,
    required this.auditorId,
    this.auditorName,
    this.documentTitle,
    required this.overallResult,
    required this.auditStatus,
    this.auditorNotes,
    required this.complianceScore,
    required this.riskScore,
    required this.riskLevel,
    this.reportFilePath,
    this.downloadUrl,
    required this.observations,
    required this.recommendations,
    required this.validationResults,
    this.createdAt,
  });

  factory AuditReportModel.fromJson(Map<String, dynamic> json) {
    List<String> parseList(dynamic val) {
      if (val is List) return val.map((e) => e.toString()).toList();
      return [];
    }

    return AuditReportModel(
      id: json['id'] is int ? json['id'] : int.parse((json['id'] ?? json['report_id'] ?? 0).toString()),
      documentId: json['document_id'] is int ? json['document_id'] : int.parse((json['document_id'] ?? 0).toString()),
      companyId: json['company_id'] != null ? (json['company_id'] is int ? json['company_id'] : int.tryParse(json['company_id'].toString())) : null,
      companyName: json['company_name'] as String?,
      auditorId: json['auditor_id'] is int ? json['auditor_id'] : int.parse((json['auditor_id'] ?? 0).toString()),
      auditorName: json['auditor_name'] as String?,
      documentTitle: json['document_title'] as String?,
      overallResult: (json['overall_result'] ?? 'VERIFIED').toString(),
      auditStatus: (json['audit_status'] ?? 'Approved').toString(),
      auditorNotes: json['auditor_notes'] as String?,
      complianceScore: json['compliance_score'] != null ? double.parse(json['compliance_score'].toString()) : 100.0,
      riskScore: json['risk_score'] != null ? double.parse(json['risk_score'].toString()) : 0.0,
      riskLevel: (json['risk_level'] ?? 'LOW').toString().toUpperCase(),
      reportFilePath: json['report_file_path'] as String?,
      downloadUrl: json['download_url'] as String?,
      observations: parseList(json['observations'] ?? (json['report_summary'] is Map ? json['report_summary']['observations'] : null)),
      recommendations: parseList(json['recommendations'] ?? (json['report_summary'] is Map ? json['report_summary']['recommendations'] : null)),
      validationResults: (json['validation_results'] is Map)
          ? Map<String, dynamic>.from(json['validation_results'])
          : (json['report_summary'] is Map && json['report_summary']['validation_results'] is Map)
              ? Map<String, dynamic>.from(json['report_summary']['validation_results'])
              : {},
      createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at']) : null,
    );
  }

  Color get overallResultColor {
    switch (overallResult.toUpperCase()) {
      case 'VERIFIED':
        return const Color(0xFF10B981);
      case 'NEEDS REVIEW':
        return const Color(0xFFF59E0B);
      case 'HIGH RISK':
      case 'TAMPERED':
        return const Color(0xFFEF4444);
      case 'INCOMPLETE':
      default:
        return const Color(0xFF6B7280);
    }
  }

  Color get riskLevelColor {
    switch (riskLevel.toUpperCase()) {
      case 'HIGH':
        return const Color(0xFFEF4444);
      case 'MEDIUM':
        return const Color(0xFFF59E0B);
      case 'LOW':
      default:
        return const Color(0xFF10B981);
    }
  }
}
