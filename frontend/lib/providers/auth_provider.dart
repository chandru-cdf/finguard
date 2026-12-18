import 'package:flutter/foundation.dart';
import '../config/api_config.dart';
import '../models/user_model.dart';
import '../services/api_service.dart';
import '../services/storage_service.dart';

enum AuthStatus { uninitialized, authenticated, unauthenticated }

/// AuthProvider handles user session, authentication APIs, and token state
class AuthProvider extends ChangeNotifier {
  AuthStatus _status = AuthStatus.uninitialized;
  UserModel? _user;
  bool _isLoading = false;
  String? _errorMessage;

  AuthStatus get status => _status;
  UserModel? get user => _user;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;
  bool get isAuthenticated => _status == AuthStatus.authenticated && _user != null;
  String get userRole => _user?.role ?? 'Company';

  AuthProvider() {
    // Register global 401 unauth callback
    ApiService.onUnauthorized = _handleUnauthorized;
    Future.microtask(() => _checkInitialAuthStatus());
  }

  /// Check authentication status on startup / splash screen
  Future<bool> checkAuthStatus() async {
    await _checkInitialAuthStatus();
    return isAuthenticated;
  }

  /// Initialize and check local storage for existing session
  Future<void> _checkInitialAuthStatus() async {
    final token = StorageService.getToken();
    final cachedUser = StorageService.getUser();

    if (token != null && cachedUser != null) {
      _user = cachedUser;
      _status = AuthStatus.authenticated;
    } else {
      _status = AuthStatus.unauthenticated;
    }
    notifyListeners();
  }

  /// POST /api/v1/auth/login
  Future<bool> login(String email, String password) async {
    _setLoading(true);
    _clearError();

    try {
      final response = await ApiService.post(
        ApiConfig.login,
        body: {
          'email': email.trim(),
          'password': password,
        },
        requiresAuth: false,
      );

      final data = response['data'];
      final token = data['access_token'];
      final userJson = data['user'];

      _user = UserModel.fromJson(userJson);
      
      // Save session locally
      await StorageService.saveToken(token);
      await StorageService.saveUser(_user!);

      _status = AuthStatus.authenticated;
      _setLoading(false);
      return true;
    } on ApiException catch (e) {
      _setError(e.message);
      _setLoading(false);
      return false;
    } catch (e) {
      _setError('Login failed: ${e.toString()}');
      _setLoading(false);
      return false;
    }
  }

  /// POST /api/v1/auth/register
  Future<bool> register({
    required String fullName,
    required String email,
    required String password,
    required String phoneNumber,
    required String role,
    String? companyName,
    String? gstNumber,
    int? companyId,
  }) async {
    _setLoading(true);
    _clearError();

    try {
      final requestBody = {
        'full_name': fullName.trim(),
        'email': email.trim(),
        'password': password,
        'phone_number': phoneNumber.trim(),
        'role': role,
        if (companyName != null) 'company_name': companyName.trim(),
        if (gstNumber != null) 'gst_number': gstNumber.trim(),
        if (companyId != null) 'company_id': companyId,
      };


      final response = await ApiService.post(
        ApiConfig.register,
        body: requestBody,
        requiresAuth: false,
      );

      final data = response['data'];
      final token = data['access_token'];
      final userJson = data['user'];

      _user = UserModel.fromJson(userJson);

      // Save session locally
      await StorageService.saveToken(token);
      await StorageService.saveUser(_user!);

      _status = AuthStatus.authenticated;
      _setLoading(false);
      return true;
    } on ApiException catch (e) {
      _setError(e.message);
      _setLoading(false);
      return false;
    } catch (e) {
      _setError('Registration failed: ${e.toString()}');
      _setLoading(false);
      return false;
    }
  }

  /// Fetch latest user profile from backend GET /api/v1/auth/me
  Future<void> fetchProfile() async {
    if (!hasToken()) return;

    try {
      final response = await ApiService.get(ApiConfig.currentProfile);
      if (response['data'] != null) {
        _user = UserModel.fromJson(response['data']);
        await StorageService.saveUser(_user!);
        notifyListeners();
      }
    } catch (e) {
      debugPrint('Failed to refresh profile: $e');
    }
  }

  /// Helper to check if token exists
  bool hasToken() => StorageService.hasToken();

  /// Logout and clear saved preferences
  Future<void> logout() async {
    await StorageService.clearAuthData();
    _user = null;
    _status = AuthStatus.unauthenticated;
    notifyListeners();
  }

  void _handleUnauthorized() {
    _user = null;
    _status = AuthStatus.unauthenticated;
    _setError('Session expired. Please sign in again.');
    notifyListeners();
  }

  void _setLoading(bool value) {
    _isLoading = value;
    notifyListeners();
  }

  void _setError(String msg) {
    _errorMessage = msg;
    notifyListeners();
  }

  void _clearError() {
    _errorMessage = null;
    notifyListeners();
  }

  void clearErrorMessage() {
    _errorMessage = null;
    notifyListeners();
  }
}
