import 'package:flutter/material.dart';

/// FinGuard Enterprise Premium FinTech Cyber Color System
class AppColors {
  // Brand Accents
  static const Color cyan = Color(0xFF00E5FF);           // Electric Cyan Accent
  static const Color primary = Color(0xFF2563EB);        // Royal Blue Primary
  static const Color primaryLight = Color(0xFF3B82F6);
  static const Color primaryDark = Color(0xFF1E3A8A);    // Deep Navy
  static const Color secondary = Color(0xFF2563EB);      // Royal Blue Secondary
  static const Color secondaryLight = Color(0xFF60A5FA);
  static const Color violet = Color(0xFF8B5CF6);         // Accent Violet

  // Backgrounds & Dark Surfaces
  static const Color darkBackground = Color(0xFF040814); // Very dark navy / near-black
  static const Color darkSurface = Color(0xFF0D1527);    // Primary Card Surface
  static const Color darkCard = Color(0xFF111A2E);       // Secondary Surface
  static const Color darkCardHover = Color(0xFF1B253B);  // Lighter Blue-Gray
  static const Color darkBorder = Color(0xFF1E2D4A);     // Subtle Border

  // Light Mode Fallback Palette
  static const Color background = Color(0xFF040814);     // Always default to dark fintech
  static const Color surface = Color(0xFF0D1527);
  static const Color card = Color(0xFF111A2E);
  static const Color border = Color(0xFF1E2D4A);

  // Status Feedback Colors
  static const Color verified = Color(0xFF10B981);       // Green / Teal Verified Status
  static const Color success = Color(0xFF10B981);
  static const Color pending = Color(0xFFF59E0B);        // Amber / Orange Pending Status
  static const Color warning = Color(0xFFF59E0B);
  static const Color highRisk = Color(0xFFEF4444);       // Red High Risk Status
  static const Color error = Color(0xFFEF4444);
  static const Color info = Color(0xFF00E5FF);

  // Text & Typography
  static const Color textPrimary = Color(0xFFFFFFFF);     // White Normal Text
  static const Color textSecondary = Color(0xFF94A3B8);   // Soft Gray / Blue-Gray
  static const Color textMuted = Color(0xFF64748B);       // Muted Text
  static const Color divider = Color(0xFF1E2D4A);

  static const Color glassBorder = Color(0x2900E5FF);
  static const Color cardShadow = Color(0x66000000);

  static const List<Color> primaryGradient = [
    Color(0xFF0D1527),
    Color(0xFF1B253B),
  ];

  static const List<Color> darkGradient = [
    Color(0xFF0D1527),
    Color(0xFF040814),
  ];
}

