import 'package:flutter/material.dart';
import '../services/storage_service.dart';

/// ThemeProvider manages application theme mode (Light / Dark)
class ThemeProvider extends ChangeNotifier {
  ThemeMode _themeMode = ThemeMode.light;

  ThemeMode get themeMode => _themeMode;
  bool get isDarkMode => _themeMode == ThemeMode.dark;

  ThemeProvider() {
    _loadThemeFromStorage();
  }

  void _loadThemeFromStorage() {
    final isDark = StorageService.isDarkMode();
    _themeMode = isDark ? ThemeMode.dark : ThemeMode.light;
    notifyListeners();
  }

  Future<void> toggleTheme(bool isDark) async {
    _themeMode = isDark ? ThemeMode.dark : ThemeMode.light;
    await StorageService.setDarkMode(isDark);
    notifyListeners();
  }
}
