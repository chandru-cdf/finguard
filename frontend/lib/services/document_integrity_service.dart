import '../models/tampering_model.dart';
import '../models/verification_summary_model.dart';
import 'api_service.dart';

/// Network Data Source Service for Phase 8 Document Tampering & Forensics APIs
class DocumentIntegrityService {
  /// Fetch Tampering Result for document ID
  static Future<TamperingResult> getTamperingResult(int docId) async {
    final response = await ApiService.get('/documents/$docId/tampering-result');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return TamperingResult.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response from Document Integrity service', statusCode: 500);
  }

  /// Run Tampering & Forensics Analysis on document ID
  static Future<TamperingResult> runTamperingAnalysis(int docId) async {
    final response = await ApiService.post('/documents/$docId/tampering-analysis');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return TamperingResult.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response running Tampering Analysis', statusCode: 500);
  }

  /// Reprocess Tampering Analysis
  static Future<TamperingResult> reprocessTamperingAnalysis(int docId) async {
    final response = await ApiService.post('/documents/$docId/tampering-analysis/reprocess');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return TamperingResult.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response reprocessing Tampering Analysis', statusCode: 500);
  }

  /// Fetch Combined Verification Summary (Phases 5, 6, 7 & 8)
  static Future<VerificationSummaryModel> getVerificationSummary(int docId) async {
    final response = await ApiService.get('/documents/$docId/verification-summary');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return VerificationSummaryModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response fetching verification summary', statusCode: 500);
  }
}
