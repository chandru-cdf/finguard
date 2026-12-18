import '../models/analytics_model.dart';
import 'api_service.dart';

/// Network API Service for FinGuard Analytics (Phase 10)
class AnalyticsApiService {
  /// Fetch Company Dashboard full analytics payload
  static Future<Map<String, dynamic>> fetchCompanyDashboard({String dateRange = 'all'}) async {
    final response = await ApiService.get('/analytics/company/dashboard', queryParams: {'date_range': dateRange});
    if (response is Map<String, dynamic> && response['data'] != null) {
      final data = response['data'];
      return {
        'summary': DashboardSummaryModel.fromJson(data['summary'] ?? {}),
        'risk_distribution': RiskDistributionModel.fromJson(data['risk_distribution'] ?? {}),
        'anomalies': AnomalySummaryModel.fromJson(data['anomalies'] ?? {}),
        'processing_stats': data['processing_stats'] ?? {},
      };
    }
    throw Exception(response['message'] ?? 'Failed to fetch company dashboard analytics');
  }

  /// Fetch Risk Analytics
  static Future<RiskDistributionModel> fetchRiskAnalytics({String dateRange = 'all'}) async {
    final response = await ApiService.get('/analytics/company/risk', queryParams: {'date_range': dateRange});
    if (response is Map<String, dynamic> && response['data'] != null) {
      return RiskDistributionModel.fromJson(response['data']['risk_distribution'] ?? {});
    }
    throw Exception('Failed to fetch risk analytics');
  }

  /// Fetch Blockchain Analytics
  static Future<BlockchainAnalyticsModel> fetchBlockchainAnalytics({String dateRange = 'all'}) async {
    final response = await ApiService.get('/analytics/company/blockchain', queryParams: {'date_range': dateRange});
    if (response is Map<String, dynamic> && response['data'] != null) {
      return BlockchainAnalyticsModel.fromJson(response['data']);
    }
    throw Exception('Failed to fetch blockchain analytics');
  }

  /// Fetch Auditor Dashboard Summary & Priority Documents
  static Future<Map<String, dynamic>> fetchAuditorDashboard({String dateRange = 'all'}) async {
    final response = await ApiService.get('/analytics/auditor/dashboard', queryParams: {'date_range': dateRange});
    if (response is Map<String, dynamic> && response['data'] != null) {
      final data = response['data'];
      final List rawPriority = data['priority_documents'] ?? [];
      return {
        'summary': AuditorDashboardSummaryModel.fromJson(data['summary'] ?? {}),
        'priority_documents': rawPriority.map((item) => PriorityDocumentModel.fromJson(item)).toList(),
      };
    }
    throw Exception('Failed to fetch auditor dashboard analytics');
  }

  /// Fetch Priority Documents Queue
  static Future<List<PriorityDocumentModel>> fetchAuditorPriorityQueue({String dateRange = 'all', int limit = 15}) async {
    final response = await ApiService.get('/analytics/auditor/priority', queryParams: {'date_range': dateRange, 'limit': limit.toString()});
    if (response is Map<String, dynamic> && response['data'] is List) {
      final List rawList = response['data'];
      return rawList.map((item) => PriorityDocumentModel.fromJson(item)).toList();
    }
    return [];
  }
}
