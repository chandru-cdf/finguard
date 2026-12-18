import 'package:flutter/material.dart';
import '../screens/splash/splash_screen.dart';
import '../screens/login/login_screen.dart';
import '../screens/register/register_screen.dart';
import '../screens/forgot_password/forgot_password_screen.dart';
import '../screens/main_mobile_shell.dart';
import '../screens/documents/documents_screen.dart';
import '../screens/documents/document_upload_screen.dart';
import '../screens/notifications/notifications_screen.dart';
import '../screens/reports/audit_report_screen.dart';
import '../screens/fraud/fraud_alert_screen.dart';

/// Centralized Mobile App Named Routes Configuration
class AppRoutes {
  static const String splash = '/splash';
  static const String login = '/login';
  static const String register = '/register';
  static const String forgotPassword = '/forgot-password';
  static const String mainShell = '/main';
  static const String documents = '/documents';
  static const String uploadDocument = '/upload-document';
  static const String notifications = '/notifications';
  static const String reports = '/reports';
  static const String fraudAlerts = '/fraud-alerts';

  static Map<String, WidgetBuilder> get routes {
    return {
      splash: (context) => const SplashScreen(),
      login: (context) => const LoginScreen(),
      register: (context) => const RegisterScreen(),
      forgotPassword: (context) => const ForgotPasswordScreen(),
      mainShell: (context) => const MainMobileShell(),
      documents: (context) => const DocumentsScreen(),
      uploadDocument: (context) => const DocumentUploadScreen(),
      notifications: (context) => const NotificationsScreen(),
      reports: (context) => const AuditReportScreen(),
      fraudAlerts: (context) => const FraudAlertScreen(),
    };
  }
}
