import '../models/tax_compliance_model.dart';
import 'api_service.dart';

/// Network Data Source Service for Phase 7 Tax Compliance & GST Validation APIs
class TaxComplianceService {
  /// Fetch Tax Compliance result for document ID
  static Future<TaxComplianceResult> getTaxValidation(int docId) async {
    final response = await ApiService.get('/documents/$docId/tax-validation');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return TaxComplianceResult.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response from Tax Compliance service', statusCode: 500);
  }

  /// Run Tax Compliance check on document ID
  static Future<TaxComplianceResult> runTaxValidation(int docId) async {
    final response = await ApiService.post('/documents/$docId/tax-validation');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return TaxComplianceResult.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response running Tax Compliance check', statusCode: 500);
  }

  /// Re-check Tax Compliance
  static Future<TaxComplianceResult> recheckTaxValidation(int docId) async {
    final response = await ApiService.post('/documents/$docId/tax-validation/recheck');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return TaxComplianceResult.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid response re-checking Tax Compliance', statusCode: 500);
  }
}
