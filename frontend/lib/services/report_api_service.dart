import '../config/api_config.dart';
import '../models/report_model.dart';
import 'api_service.dart';

/// Network API Service for FinGuard Audit Reports (Phase 9)
class ReportApiService {
  /// Generate or regenerate structured PDF audit report for a document
  static Future<AuditReportModel> generateAuditReport(int documentId) async {
    final response = await ApiService.post('/audit-reports/generate/$documentId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return AuditReportModel.fromJson(response['data']);
    }
    throw Exception(response['message'] ?? 'Failed to generate audit report');
  }

  /// Fetch all audit reports accessible to authenticated user
  static Future<List<AuditReportModel>> fetchReports({int? companyId, int? documentId}) async {
    final Map<String, String> queryParams = {};
    if (companyId != null) queryParams['company_id'] = companyId.toString();
    if (documentId != null) queryParams['document_id'] = documentId.toString();

    final response = await ApiService.get('/audit-reports', queryParams: queryParams);
    if (response is Map<String, dynamic> && response['data'] != null) {
      if (response['data'] is List) {
        final List rawList = response['data'];
        return rawList.map((item) => AuditReportModel.fromJson(item)).toList();
      } else if (response['data'] is Map<String, dynamic> && response['data']['data'] is List) {
        final List rawList = response['data']['data'];
        return rawList.map((item) => AuditReportModel.fromJson(item)).toList();
      }
    }
    return [];
  }

  /// Get details for a specific audit report
  static Future<AuditReportModel> getReportDetails(int reportId) async {
    final response = await ApiService.get('/audit-reports/$reportId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return AuditReportModel.fromJson(response['data']);
    }
    throw Exception(response['message'] ?? 'Failed to fetch audit report details');
  }

  /// Get latest audit report for a document
  static Future<AuditReportModel?> fetchLatestDocumentReport(int documentId) async {
    try {
      final response = await ApiService.get('/documents/$documentId/audit-report');
      if (response is Map<String, dynamic> && response['data'] != null) {
        return AuditReportModel.fromJson(response['data']);
      }
    } catch (_) {}
    return null;
  }

  /// Get absolute download URL for a report PDF file
  static String getReportDownloadUrl(int reportId) {
    return '${ApiConfig.baseUrl}/audit-reports/$reportId/download';
  }
}
