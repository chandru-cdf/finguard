import 'dart:async';
import '../config/api_config.dart';
import '../models/fraud_model.dart';
import 'api_service.dart';

/// Network API Service for FinGuard ML Fraud Detection & Risk Analysis
class FraudApiService {
  /// Fetch fraud detection result for a document
  static Future<FraudResultModel> getFraudResult(int docId) async {
    try {
      final response = await ApiService.get('${ApiConfig.documentsEndpoint}/$docId/fraud-result');
      if (response is Map<String, dynamic> && response['data'] != null) {
        return FraudResultModel.fromJson(response['data']);
      }
    } catch (_) {
      // Fallback endpoint retry
      final response = await ApiService.get('/ml/documents/$docId/fraud-check');
      if (response is Map<String, dynamic> && response['data'] != null) {
        return FraudResultModel.fromJson(response['data']);
      }
    }
    throw ApiException(message: 'Failed to retrieve fraud analysis result.', statusCode: 500);
  }

  /// Trigger ML Fraud Analysis for document
  static Future<FraudResultModel> runFraudAnalysis(int docId) async {
    final response = await ApiService.post('${ApiConfig.documentsEndpoint}/$docId/fraud-analysis');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return FraudResultModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to run fraud analysis.', statusCode: 500);
  }

  /// Reprocess ML Fraud Analysis for document
  static Future<FraudResultModel> reprocessFraudAnalysis(int docId) async {
    final response = await ApiService.post('${ApiConfig.documentsEndpoint}/$docId/fraud-analysis/reprocess');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return FraudResultModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to reprocess fraud analysis.', statusCode: 500);
  }

  /// Fetch all high-risk and suspicious fraud alerts
  static Future<List<FraudResultModel>> fetchFraudAlerts() async {
    final response = await ApiService.get('${ApiConfig.documentsEndpoint}/fraud-alerts');
    if (response is Map<String, dynamic> && response['data'] is List) {
      final List rawList = response['data'];
      return rawList.map((item) => FraudResultModel.fromJson(item)).toList();
    }
    return [];
  }

  /// Submit auditor review decision (Approve, Reject, Request Correction)
  static Future<Map<String, dynamic>> submitAuditorReview(int docId, String action, String remarks) async {
    final response = await ApiService.post(
      '${ApiConfig.documentsEndpoint}/$docId/auditor-review',
      body: {'action': action, 'remarks': remarks},
    );
    if (response is Map<String, dynamic> && response['data'] != null) {
      return response['data'];
    }
    throw ApiException(message: 'Failed to log auditor review action.', statusCode: 500);
  }
}
