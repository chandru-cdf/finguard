import 'package:shared_preferences/shared_preferences.dart';
import '../models/user_model.dart';
import '../utils/constants.dart';

/// Service class to encapsulate SharedPreferences key-value storage operations
class StorageService {
  static SharedPreferences? _prefs;

  /// Initialize SharedPreferences instance
  static Future<void> init() async {
    _prefs = await SharedPreferences.getInstance();
  }

  static SharedPreferences get prefs {
    if (_prefs == null) {
      throw Exception('StorageService has not been initialized. Call init() in main().');
    }
    return _prefs!;
  }

  /// Save JWT Authentication Token
  static Future<bool> saveToken(String token) async {
    return await prefs.setString(AppConstants.keyJwtToken, token);
  }

  /// Get Stored JWT Token
  static String? getToken() {
    return prefs.getString(AppConstants.keyJwtToken);
  }

  /// Check if JWT Token exists
  static bool hasToken() {
    final token = getToken();
    return token != null && token.isNotEmpty;
  }

  /// Save Current Authenticated User Object
  static Future<bool> saveUser(UserModel user) async {
    return await prefs.setString(AppConstants.keyUserData, user.toRawJson());
  }

  /// Get Current User Object
  static UserModel? getUser() {
    final rawJson = prefs.getString(AppConstants.keyUserData);
    if (rawJson == null || rawJson.isEmpty) return null;
    try {
      return UserModel.fromRawJson(rawJson);
    } catch (_) {
      return null;
    }
  }

  /// Save Dark Mode Preference
  static Future<bool> setDarkMode(bool isDark) async {
    return await prefs.setBool(AppConstants.keyIsDarkMode, isDark);
  }

  /// Get Dark Mode Preference
  static bool isDarkMode() {
    return prefs.getBool(AppConstants.keyIsDarkMode) ?? false;
  }

  /// Clear all authentication & user session data
  static Future<void> clearAuthData() async {
    await prefs.remove(AppConstants.keyJwtToken);
    await prefs.remove(AppConstants.keyUserData);
  }
}
