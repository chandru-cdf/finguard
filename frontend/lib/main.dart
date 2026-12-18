import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import 'providers/auth_provider.dart';
import 'providers/theme_provider.dart';
import 'providers/dashboard_provider.dart';
import 'providers/document_provider.dart';
import 'providers/analytics_provider.dart';
import 'services/storage_service.dart';
import 'theme/app_theme.dart';
import 'screens/splash/splash_screen.dart';
import 'widgets/cyber_security_background.dart';

void main() async {
  // Ensure Flutter engine bindings are initialized
  WidgetsFlutterBinding.ensureInitialized();

  // Allow Google Fonts runtime fetching
  GoogleFonts.config.allowRuntimeFetching = true;

  // Initialize local SharedPreferences storage engine
  await StorageService.init();

  runApp(const FinGuardApp());
}

/// FinGuard Root Application Shell with Mobile Screen Wrapper
class FinGuardApp extends StatelessWidget {
  const FinGuardApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()),
        ChangeNotifierProvider(create: (_) => ThemeProvider()),
        ChangeNotifierProvider(create: (_) => DashboardProvider()),
        ChangeNotifierProvider(create: (_) => DocumentProvider()),
        ChangeNotifierProvider(create: (_) => AnalyticsProvider()),
      ],
      child: Consumer<ThemeProvider>(
        builder: (context, themeProvider, child) {
          return MaterialApp(
            title: 'FinGuard - Smart Financial Auditing System',
            debugShowCheckedModeBanner: false,
            theme: AppTheme.lightTheme,
            darkTheme: AppTheme.darkTheme,
            themeMode: themeProvider.themeMode,
            builder: (context, child) {
              return MobileFrameWrapper(child: child ?? const SplashScreen());
            },
            home: const SplashScreen(),
          );
        },
      ),
    );
  }
}

/// Wraps the application layout in a Cyber Security-themed 412px Mobile Frame on Desktop/Browser
class MobileFrameWrapper extends StatelessWidget {
  final Widget child;

  const MobileFrameWrapper({super.key, required this.child});

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        // If device screen is wider than 500px (Desktop / Web browser window)
        if (constraints.maxWidth > 500) {
          return Scaffold(
            backgroundColor: const Color(0xFF040814),
            body: CyberSecurityBackground(
              child: Center(
                child: Container(
                  width: 412, // Standard Mobile Phone width
                  height: constraints.maxHeight > 880 ? 860 : constraints.maxHeight * 0.94,
                  margin: const EdgeInsets.symmetric(vertical: 20),
                  decoration: BoxDecoration(
                    color: const Color(0xFF040814),
                    borderRadius: BorderRadius.circular(36),
                    border: Border.all(
                      color: const Color(0xFF00E5FF).withValues(alpha: 0.35),
                      width: 2.0,
                    ),
                    boxShadow: [
                      BoxShadow(
                        color: const Color(0xFF0052FF).withValues(alpha: 0.25),
                        blurRadius: 36,
                        spreadRadius: 2,
                        offset: const Offset(0, 8),
                      ),
                    ],
                  ),
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(33),
                    child: child,
                  ),
                ),
              ),
            ),
          );
        }

        // On actual mobile device (screen width <= 500px), render full screen
        return child;
      },
    );
  }
}

