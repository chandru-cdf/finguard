/// FinGuard Global Constants
class AppConstants {
  static const String appName = 'FinGuard';
  static const String appTagline = 'Smart Financial Auditing & Compliance System';
  static const String appVersion = 'v1.0.0 (Phase 3)';

  // SharedPreferences Keys
  static const String keyJwtToken = 'finguard_jwt_token';
  static const String keyUserData = 'finguard_user_data';
  static const String keyIsDarkMode = 'finguard_is_dark_mode';

  // Role Constants
  static const String roleAdmin = 'Admin';
  static const String roleCompany = 'Company';
  static const String roleAuditor = 'Auditor';

  static const List<String> availableRoles = [
    roleAdmin,
    roleCompany,
    roleAuditor,
  ];
}
