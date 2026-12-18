import 'package:flutter/foundation.dart';

/// FinGuard Centralized API Configuration & Cross-Platform Network Host Resolver
class ApiConfig {
  /// Custom LAN IP override for physical Android/iOS device testing over Wi-Fi
  /// Example: '192.168.1.100' or '10.0.0.5'
  static String? _customHost;

  /// Sets custom server IP host for physical phone testing
  static void setCustomHost(String? host) {
    if (host != null && host.trim().isNotEmpty) {
      _customHost = host.trim();
    } else {
      _customHost = null;
    }
  }

  /// Gets current configured server host
  static String? get customHost => _customHost;

  /// Development local server base URL:
  /// - Physical Phone (Wi-Fi LAN): http://<PC-LAN-IP>:5000/api/v1 (e.g. http://192.168.1.100:5000/api/v1)
  /// - Android Emulator: http://10.0.2.2:5000/api/v1
  /// - iOS Simulator / Web / Desktop: http://127.0.0.1:5000/api/v1
  static String get baseUrl {
    if (_customHost != null && _customHost!.isNotEmpty) {
      return 'http://$_customHost:5000/api/v1';
    }

    if (kIsWeb) {
      return 'http://127.0.0.1:5000/api/v1';
    } else if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:5000/api/v1';
    } else {
      return 'http://127.0.0.1:5000/api/v1';
    }
  }

  /// Request timeout in seconds
  static const int timeoutSeconds = 15;

  // Authentication Endpoints
  static const String register = '/auth/register';
  static const String login = '/auth/login';
  static const String currentProfile = '/auth/me';
  static const String authStatus = '/auth/status';

  // Dashboard & Metrics Endpoints
  static const String healthCheck = '/health';
  static const String adminMetrics = '/admin/metrics';
  static const String companyMetrics = '/company/metrics';
  static const String auditorMetrics = '/auditor/metrics';

  // Notification Endpoints
  static const String notifications = '/notifications';

  // Document Endpoints
  static const String documentsEndpoint = '/documents';

  // Header Constants
  static const String contentTypeHeader = 'Content-Type';
  static const String jsonContentType = 'application/json';
  static const String authHeader = 'Authorization';

  static String bearerToken(String token) => 'Bearer $token';
}
