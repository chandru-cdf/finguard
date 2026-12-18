import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../providers/auth_provider.dart';
import '../login/login_screen.dart';
import '../main_mobile_shell.dart';

/// Premium Cyber-Fintech Splash Screen for FinGuard Mobile App
class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;

  // Staggered Animation Sequence
  late Animation<double> _logoFadeAnimation;
  late Animation<double> _logoScaleAnimation;
  late Animation<double> _glowAnimation;
  late Animation<double> _textFadeAnimation;
  late Animation<double> _loaderFadeAnimation;

  @override
  void initState() {
    super.initState();

    // Configure system UI for dark edge-to-edge futuristic splash experience
    SystemChrome.setSystemUIOverlayStyle(
      const SystemUiOverlayStyle(
        statusBarColor: Colors.transparent,
        statusBarIconBrightness: Brightness.light,
        statusBarBrightness: Brightness.dark,
        systemNavigationBarColor: Color(0xFF050811),
        systemNavigationBarIconBrightness: Brightness.light,
      ),
    );

    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1800),
    );

    // 1. Logo Fade In (0% -> 45%)
    _logoFadeAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(
        parent: _controller,
        curve: const Interval(0.0, 0.45, curve: Curves.easeIn),
      ),
    );

    // 2. Logo Scale (0% -> 60%: 0.88 -> 1.0)
    _logoScaleAnimation = Tween<double>(begin: 0.88, end: 1.0).animate(
      CurvedAnimation(
        parent: _controller,
        curve: const Interval(0.0, 0.60, curve: Curves.easeOutCubic),
      ),
    );

    // 3. Subtle Cyber Glow Pulse (20% -> 80%)
    _glowAnimation = Tween<double>(begin: 0.2, end: 0.85).animate(
      CurvedAnimation(
        parent: _controller,
        curve: const Interval(0.20, 0.80, curve: Curves.easeInOut),
      ),
    );

    // 4. App Name & Subtitle Fade In (35% -> 80%)
    _textFadeAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(
        parent: _controller,
        curve: const Interval(0.35, 0.80, curve: Curves.easeOut),
      ),
    );

    // 5. Loading Indicator Fade In (55% -> 100%)
    _loaderFadeAnimation = Tween<double>(begin: 0.0, end: 1.0).animate(
      CurvedAnimation(
        parent: _controller,
        curve: const Interval(0.55, 1.0, curve: Curves.easeIn),
      ),
    );

    _controller.forward();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _checkAuthAndNavigate();
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  /// Initialize application session state and navigate to the target screen
  Future<void> _checkAuthAndNavigate() async {
    final startTime = DateTime.now();

    bool isAuthenticated = false;

    try {
      if (mounted) {
        final authProvider = Provider.of<AuthProvider>(context, listen: false);
        isAuthenticated = await authProvider.checkAuthStatus();
      }
    } catch (e) {
      debugPrint('Initialization error during splash: $e');
      isAuthenticated = false;
    }

    // Ensure minimum splash animation display time (~2.0 seconds) for premium aesthetic
    final elapsedTime = DateTime.now().difference(startTime);
    const minSplashDuration = Duration(milliseconds: 2000);
    if (elapsedTime < minSplashDuration) {
      await Future.delayed(minSplashDuration - elapsedTime);
    }

    if (!mounted) return;

    if (isAuthenticated) {
      Navigator.pushReplacement(
        context,
        PageRouteBuilder(
          pageBuilder: (_, __, ___) => const MainMobileShell(),
          transitionsBuilder: (_, animation, __, child) {
            return FadeTransition(opacity: animation, child: child);
          },
          transitionDuration: const Duration(milliseconds: 400),
        ),
      );
    } else {
      Navigator.pushReplacement(
        context,
        PageRouteBuilder(
          pageBuilder: (_, __, ___) => const LoginScreen(),
          transitionsBuilder: (_, animation, __, child) {
            return FadeTransition(opacity: animation, child: child);
          },
          transitionDuration: const Duration(milliseconds: 400),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final size = MediaQuery.of(context).size;
    final logoSize = size.width * 0.36 < 130.0 ? 130.0 : (size.width * 0.36 > 170.0 ? 170.0 : size.width * 0.36);

    return Scaffold(
      backgroundColor: const Color(0xFF050811), // Near-black deep navy base
      body: Stack(
        alignment: Alignment.center,
        children: [
          // Background Atmospheric Gradients & Cyber Glow
          Positioned.fill(
            child: Container(
              decoration: const BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Color(0xFF050811),
                    Color(0xFF080D1A),
                    Color(0xFF0D1224),
                    Color(0xFF050811),
                  ],
                  stops: [0.0, 0.35, 0.70, 1.0],
                ),
              ),
            ),
          ),

          // Ambient Blue/Cyan Radial Glow (Top Center)
          Positioned(
            top: size.height * 0.25,
            child: AnimatedBuilder(
              animation: _glowAnimation,
              builder: (context, child) {
                return Container(
                  width: logoSize * 2.2,
                  height: logoSize * 2.2,
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: RadialGradient(
                      colors: [
                        const Color(0xFF06B6D4).withValues(alpha: 0.18 * _glowAnimation.value),
                        const Color(0xFF3B82F6).withValues(alpha: 0.12 * _glowAnimation.value),
                        const Color(0xFF8B5CF6).withValues(alpha: 0.05 * _glowAnimation.value),
                        Colors.transparent,
                      ],
                      stops: const [0.0, 0.4, 0.7, 1.0],
                    ),
                  ),
                );
              },
            ),
          ),

          // Main Center Content Column
          SafeArea(
            child: Center(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 24.0),
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Spacer(flex: 4),

                    // FinGuard Shield Logo with Staggered Entrance & Scale
                    AnimatedBuilder(
                      animation: _controller,
                      builder: (context, child) {
                        return Transform.scale(
                          scale: _logoScaleAnimation.value,
                          child: Opacity(
                            opacity: _logoFadeAnimation.value,
                            child: Container(
                              width: logoSize,
                              height: logoSize,
                              decoration: BoxDecoration(
                                shape: BoxShape.circle,
                                boxShadow: [
                                  BoxShadow(
                                    color: const Color(0xFF06B6D4).withValues(
                                      alpha: 0.25 * _glowAnimation.value,
                                    ),
                                    blurRadius: 36,
                                    spreadRadius: 2,
                                  ),
                                  BoxShadow(
                                    color: const Color(0xFF8B5CF6).withValues(
                                      alpha: 0.15 * _glowAnimation.value,
                                    ),
                                    blurRadius: 48,
                                    spreadRadius: 4,
                                  ),
                                ],
                              ),
                              child: Image.asset(
                                'assets/images/finguard_logo.png',
                                fit: BoxFit.contain,
                                filterQuality: FilterQuality.high,
                                semanticLabel: 'FinGuard Shield Logo',
                              ),
                            ),
                          ),
                        );
                      },
                    ),

                    const SizedBox(height: 32),

                    // App Title: FinGuard
                    FadeTransition(
                      opacity: _textFadeAnimation,
                      child: Text(
                        'FinGuard',
                        style: GoogleFonts.outfit(
                          fontSize: 36,
                          fontWeight: FontWeight.w700,
                          letterSpacing: 1.2,
                          color: Colors.white,
                          shadows: [
                            Shadow(
                              color: const Color(0xFF06B6D4).withValues(alpha: 0.4),
                              blurRadius: 16,
                            ),
                          ],
                        ),
                      ),
                    ),

                    const SizedBox(height: 10),

                    // Subtitle: Intelligent Financial Security
                    FadeTransition(
                      opacity: _textFadeAnimation,
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 5,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.white.withValues(alpha: 0.04),
                          borderRadius: BorderRadius.circular(20),
                          border: Border.all(
                            color: const Color(0xFF06B6D4).withValues(alpha: 0.2),
                            width: 1,
                          ),
                        ),
                        child: Text(
                          'Intelligent Financial Security',
                          style: GoogleFonts.inter(
                            fontSize: 12,
                            fontWeight: FontWeight.w500,
                            letterSpacing: 0.8,
                            color: const Color(0xFF94A3B8),
                          ),
                        ),
                      ),
                    ),

                    const Spacer(flex: 3),

                    // Minimal Cyan Loading Indicator
                    FadeTransition(
                      opacity: _loaderFadeAnimation,
                      child: SizedBox(
                        width: 22,
                        height: 22,
                        child: CircularProgressIndicator(
                          strokeWidth: 2.2,
                          valueColor: const AlwaysStoppedAnimation<Color>(
                            Color(0xFF06B6D4),
                          ),
                          backgroundColor: Colors.white.withValues(alpha: 0.08),
                        ),
                      ),
                    ),

                    const SizedBox(height: 48),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
