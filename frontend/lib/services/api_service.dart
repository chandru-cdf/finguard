import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import '../config/api_config.dart';
import 'storage_service.dart';

/// Custom API Exception for HTTP & Network Errors
class ApiException implements Exception {
  final String message;
  final int statusCode;
  final Map<String, dynamic>? errors;

  ApiException({
    required this.message,
    this.statusCode = 500,
    this.errors,
  });

  @override
  String toString() => 'ApiException [$statusCode]: $message';
}

/// Generic HTTP Network Client for FinGuard APIs
class ApiService {
  static Function()? onUnauthorized;

  /// Build standard headers with optional JWT Authorization
  static Map<String, String> _getHeaders({bool requiresAuth = true}) {
    final headers = {
      ApiConfig.contentTypeHeader: ApiConfig.jsonContentType,
      'Accept': ApiConfig.jsonContentType,
    };

    if (requiresAuth) {
      final token = StorageService.getToken();
      if (token != null && token.isNotEmpty) {
        headers[ApiConfig.authHeader] = ApiConfig.bearerToken(token);
      }
    }

    return headers;
  }

  /// Execute GET request
  static Future<dynamic> get(
    String endpoint, {
    bool requiresAuth = true,
    Map<String, String>? queryParams,
  }) async {
    Uri uri = Uri.parse('${ApiConfig.baseUrl}$endpoint');
    if (queryParams != null && queryParams.isNotEmpty) {
      uri = uri.replace(queryParameters: queryParams);
    }

    try {
      final response = await http
          .get(
            uri,
            headers: _getHeaders(requiresAuth: requiresAuth),
          )
          .timeout(const Duration(seconds: ApiConfig.timeoutSeconds));

      return _processResponse(response);
    } on TimeoutException {
      throw ApiException(
        message: 'Connection timed out. Please check your network connection.',
        statusCode: 408,
      );
    } on SocketException {
      throw ApiException(
        message: 'Unable to connect to FinGuard backend server.',
        statusCode: 503,
      );
    } catch (e) {
      if (e is ApiException) rethrow;
      throw ApiException(message: 'Unexpected network error: ${e.toString()}');
    }
  }

  /// Execute POST request
  static Future<dynamic> post(
    String endpoint, {
    dynamic body,
    bool requiresAuth = true,
  }) async {
    final uri = Uri.parse('${ApiConfig.baseUrl}$endpoint');

    try {
      final response = await http
          .post(
            uri,
            headers: _getHeaders(requiresAuth: requiresAuth),
            body: body != null ? json.encode(body) : null,
          )
          .timeout(const Duration(seconds: ApiConfig.timeoutSeconds));

      return _processResponse(response);
    } on TimeoutException {
      throw ApiException(
        message: 'Server request timed out. Please try again.',
        statusCode: 408,
      );
    } on SocketException {
      throw ApiException(
        message: 'Unable to connect to FinGuard backend server.',
        statusCode: 503,
      );
    } catch (e) {
      if (e is ApiException) rethrow;
      throw ApiException(message: 'Unexpected network error: ${e.toString()}');
    }
  }

  /// Execute PUT request
  static Future<dynamic> put(
    String endpoint, {
    dynamic body,
    bool requiresAuth = true,
  }) async {
    final uri = Uri.parse('${ApiConfig.baseUrl}$endpoint');

    try {
      final response = await http
          .put(
            uri,
            headers: _getHeaders(requiresAuth: requiresAuth),
            body: body != null ? json.encode(body) : null,
          )
          .timeout(const Duration(seconds: ApiConfig.timeoutSeconds));

      return _processResponse(response);
    } on TimeoutException {
      throw ApiException(
        message: 'Update request timed out.',
        statusCode: 408,
      );
    } on SocketException {
      throw ApiException(
        message: 'Unable to connect to FinGuard backend server.',
        statusCode: 503,
      );
    } catch (e) {
      if (e is ApiException) rethrow;
      throw ApiException(message: 'Unexpected network error: ${e.toString()}');
    }
  }

  /// Execute DELETE request
  static Future<dynamic> delete(
    String endpoint, {
    bool requiresAuth = true,
  }) async {
    final uri = Uri.parse('${ApiConfig.baseUrl}$endpoint');

    try {
      final response = await http
          .delete(
            uri,
            headers: _getHeaders(requiresAuth: requiresAuth),
          )
          .timeout(const Duration(seconds: ApiConfig.timeoutSeconds));

      return _processResponse(response);
    } on TimeoutException {
      throw ApiException(
        message: 'Delete request timed out.',
        statusCode: 408,
      );
    } on SocketException {
      throw ApiException(
        message: 'Unable to connect to FinGuard backend server.',
        statusCode: 503,
      );
    } catch (e) {
      if (e is ApiException) rethrow;
      throw ApiException(message: 'Unexpected network error: ${e.toString()}');
    }
  }

  /// Process HTTP Response and extract JSON data or raise ApiException
  static dynamic _processResponse(http.Response response) {
    Map<String, dynamic> bodyJson = {};
    try {
      if (response.body.isNotEmpty) {
        bodyJson = json.decode(response.body);
      }
    } catch (_) {
      // Body is not JSON
    }

    final int status = response.statusCode;

    if (status >= 200 && status < 300) {
      return bodyJson;
    }

    // Handle Unauthorized / JWT Expiry
    if (status == 401) {
      StorageService.clearAuthData();
      if (onUnauthorized != null) {
        onUnauthorized!();
      }
      final msg = bodyJson['message'] ?? 'Session expired. Please log in again.';
      throw ApiException(message: msg, statusCode: 401);
    }

    final String errorMsg = bodyJson['message'] ??
        bodyJson['error'] ??
        'Request failed with status code $status';
    final Map<String, dynamic>? errors = bodyJson['errors'];

    throw ApiException(
      message: errorMsg,
      statusCode: status,
      errors: errors,
    );
  }
}
