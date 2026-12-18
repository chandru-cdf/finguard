import 'dart:io' show Platform;
import 'package:flutter/foundation.dart' show kIsWeb;

/// Environment & Cross-Platform Dynamic Host Configuration
class AppConfig {
  static const String appName = 'FinGuard';
  static const String packageName = 'com.finguard.audit';
  static const String version = '1.0.0';

  /// Optional override for LAN IP when testing on physical Android/iOS devices (e.g., 'http://192.168.1.100:5000')
  static String? customLanIpHost;

  /// Dynamic API Base URL detection based on platform target
  static String get apiBaseUrl {
    if (customLanIpHost != null && customLanIpHost!.isNotEmpty) {
      return customLanIpHost!;
    }

    if (kIsWeb) {
      return 'http://127.0.0.1:5000/api/v1';
    }

    if (Platform.isAndroid) {
      // 10.0.2.2 points to host PC localhost from Android Emulator
      return 'http://10.0.2.2:5000/api/v1';
    }

    if (Platform.isIOS) {
      // 127.0.0.1 points to host Mac from iOS Simulator
      return 'http://127.0.0.1:5000/api/v1';
    }

    // Default Desktop / Localhost
    return 'http://127.0.0.1:5000/api/v1';
  }
}
