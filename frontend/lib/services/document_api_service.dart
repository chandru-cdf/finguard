import 'dart:async';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/api_config.dart';
import '../models/document_model.dart';
import 'api_service.dart';
import 'storage_service.dart';

/// Network Data Source Service for FinGuard Document APIs
class DocumentApiService {
  /// Fetch documents with search, category filter, and status filter
  static Future<List<DocumentModel>> fetchDocuments({
    String? category,
    String? status,
    String? search,
    String? fileType,
    int? companyId,
  }) async {
    final Map<String, String> queryParams = {};

    if (category != null && category.isNotEmpty && category != 'All') {
      queryParams['category'] = category;
    }
    if (status != null && status.isNotEmpty && status != 'All') {
      queryParams['status'] = status;
    }
    if (search != null && search.trim().isNotEmpty) {
      queryParams['search'] = search.trim();
    }
    if (fileType != null && fileType.isNotEmpty) {
      queryParams['file_type'] = fileType;
    }
    if (companyId != null) {
      queryParams['company_id'] = companyId.toString();
    }

    final response = await ApiService.get(
      ApiConfig.documentsEndpoint,
      queryParams: queryParams,
    );

    if (response is Map<String, dynamic> && response['data'] != null) {
      if (response['data'] is List) {
        final List rawList = response['data'];
        return rawList.map((item) => DocumentModel.fromJson(item)).toList();
      } else if (response['data'] is Map<String, dynamic> && response['data']['data'] is List) {
        final List rawList = response['data']['data'];
        return rawList.map((item) => DocumentModel.fromJson(item)).toList();
      }
    }

    return [];
  }

  /// Single document details
  static Future<DocumentModel> fetchDocumentById(int docId) async {
    final response = await ApiService.get('${ApiConfig.documentsEndpoint}/$docId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return DocumentModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Invalid document response format', statusCode: 500);
  }

  /// Secure Upload Document with progress stream callbacks
  static Future<DocumentModel> uploadDocument({
    required List<int> fileBytes,
    required String filename,
    required String category,
    String? title,
    String? description,
    int? companyId,
    void Function(double progress)? onProgress,
  }) async {
    final uri = Uri.parse('${ApiConfig.baseUrl}${ApiConfig.documentsEndpoint}/upload');
    final token = StorageService.getToken();
    if (token == null || token.isEmpty) {
      ApiService.onUnauthorized?.call();
      throw ApiException(
        message: 'Session expired or missing authentication token. Please log in to upload documents.',
        statusCode: 401,
      );
    }

    final request = http.MultipartRequest('POST', uri);

    // Headers
    request.headers[ApiConfig.authHeader] = ApiConfig.bearerToken(token);
    request.headers['Accept'] = ApiConfig.jsonContentType;

    // Form fields
    request.fields['document_category'] = category;
    if (title != null && title.trim().isNotEmpty) {
      request.fields['title'] = title.trim();
    }
    if (description != null && description.trim().isNotEmpty) {
      request.fields['description'] = description.trim();
    }
    if (companyId != null) {
      request.fields['company_id'] = companyId.toString();
    }

    // Attach Multipart File
    final multipartFile = http.MultipartFile.fromBytes(
      'file',
      fileBytes,
      filename: filename,
    );
    request.files.add(multipartFile);

    final client = http.Client();
    try {
      if (onProgress != null) {
        onProgress(0.5);
      }
      final responseStream = await client.send(request).timeout(
        const Duration(seconds: ApiConfig.timeoutSeconds * 2),
      );
      if (onProgress != null) {
        onProgress(1.0);
      }
      final response = await http.Response.fromStream(responseStream);

      Map<String, dynamic> bodyJson = {};
      try {
        if (response.body.isNotEmpty) {
          bodyJson = json.decode(response.body);
        }
      } catch (_) {}

      if (response.statusCode == 401) {
        ApiService.onUnauthorized?.call();
        throw ApiException(
          message: 'Authentication session expired. Please log in again.',
          statusCode: 401,
        );
      }

      if (response.statusCode >= 200 && response.statusCode < 300) {
        if (bodyJson['data'] != null) {
          return DocumentModel.fromJson(bodyJson['data']);
        }
        throw ApiException(message: 'Document uploaded, but server response missing data.');
      } else {
        final errorMsg = bodyJson['message'] ?? 'Upload failed with status ${response.statusCode}';
        final errors = bodyJson['errors'] as Map<String, dynamic>?;
        throw ApiException(
          message: errorMsg,
          statusCode: response.statusCode,
          errors: errors,
        );
      }
    } on TimeoutException {
      throw ApiException(message: 'Document upload timed out. Please try again.', statusCode: 408);
    } catch (e) {
      if (e is ApiException) rethrow;
      throw ApiException(message: 'Upload error: ${e.toString()}');
    } finally {
      client.close();
    }
  }

  /// Delete document by ID
  static Future<bool> deleteDocument(int docId) async {
    final response = await ApiService.delete('${ApiConfig.documentsEndpoint}/$docId');
    if (response is Map<String, dynamic>) {
      return response['status'] == 'success' || response['message'] != null;
    }
    return true;
  }

  /// Returns full URL for document preview stream
  static String getPreviewUrl(int docId) {
    return '${ApiConfig.baseUrl}${ApiConfig.documentsEndpoint}/$docId/file';
  }
}
