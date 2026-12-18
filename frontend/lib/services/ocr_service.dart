import 'dart:async';
import '../config/api_config.dart';
import '../models/extracted_data.dart';
import 'api_service.dart';

/// Network API Service for FinGuard OCR & Financial Field Extraction
class OcrService {
  /// Trigger OCR processing on document
  static Future<ExtractedDataModel> runOcr(int docId) async {
    final response = await ApiService.post('${ApiConfig.documentsEndpoint}/$docId/ocr');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return ExtractedDataModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to run OCR analysis.', statusCode: 500);
  }

  /// Get extracted OCR financial data for document
  static Future<ExtractedDataModel> getExtractedData(int docId) async {
    final response = await ApiService.get('${ApiConfig.documentsEndpoint}/$docId/ocr');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return ExtractedDataModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to retrieve OCR data.', statusCode: 500);
  }

  /// Force reprocess OCR on document
  static Future<ExtractedDataModel> reprocessOcr(int docId) async {
    final response = await ApiService.post('${ApiConfig.documentsEndpoint}/$docId/reprocess-ocr');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return ExtractedDataModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to reprocess document OCR.', statusCode: 500);
  }

  /// Fetch raw unformatted OCR text output
  static Future<String> getRawOcrText(int docId) async {
    final response = await ApiService.get('${ApiConfig.documentsEndpoint}/$docId/ocr/raw');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return response['data']['raw_text'] ?? response['data']['raw_ocr_text'] ?? '';
    }
    return '';
  }

  /// Submit manual field corrections by user/auditor
  static Future<ExtractedDataModel> updateExtractedFields(int docId, Map<String, dynamic> payload) async {
    final response = await ApiService.put('${ApiConfig.documentsEndpoint}/$docId/ocr', body: payload);
    if (response is Map<String, dynamic> && response['data'] != null) {
      return ExtractedDataModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to update manual corrections.', statusCode: 500);
  }
}

