import 'package:flutter/material.dart';

/// FinGuard High-Tech Cyber Security Vault Background Component
class CyberSecurityBackground extends StatelessWidget {
  final Widget child;
  final bool showGrid;

  const CyberSecurityBackground({
    super.key,
    required this.child,
    this.showGrid = true,
  });

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        // 1. Deep Cyber Vault Base Gradient
        Container(
          decoration: const BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [
                Color(0xFF040814), // Deep Cyber Vault Dark
                Color(0xFF0A1124), // Midnight Cyber Security Navy
                Color(0xFF050916), // Deep Cyber Base
              ],
            ),
          ),
        ),

        // 2. Ambient Cyber Security Glow - Top Right (Electric Blue Aura)
        Positioned(
          top: -100,
          right: -100,
          child: Container(
            width: 380,
            height: 380,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: RadialGradient(
                colors: [
                  const Color(0xFF0052FF).withValues(alpha: 0.16),
                  const Color(0xFF0052FF).withValues(alpha: 0.0),
                ],
              ),
            ),
          ),
        ),

        // 3. Ambient Security Verification Glow - Bottom Left (Cyan/Emerald Security Aura)
        Positioned(
          bottom: -120,
          left: -120,
          child: Container(
            width: 420,
            height: 420,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: RadialGradient(
                colors: [
                  const Color(0xFF00E5FF).withValues(alpha: 0.14),
                  const Color(0xFF00E5FF).withValues(alpha: 0.0),
                ],
              ),
            ),
          ),
        ),

        // 4. Center Cyber Node Core Glow
        Positioned(
          top: 180,
          left: -40,
          child: Container(
            width: 250,
            height: 250,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: RadialGradient(
                colors: [
                  const Color(0xFF1E3A8A).withValues(alpha: 0.20),
                  const Color(0xFF1E3A8A).withValues(alpha: 0.0),
                ],
              ),
            ),
          ),
        ),

        // 5. Cyber Security Grid & Circuit Graphics Layer
        if (showGrid)
          Positioned.fill(
            child: CustomPaint(
              painter: CyberSecurityPainter(),
            ),
          ),

        // 6. Main Foreground Content Layer
        Positioned.fill(
          child: child,
        ),
      ],
    );
  }
}

/// Custom Painter for Cyber Security Grid, Node Crosshairs & Digital Circuit Lines
class CyberSecurityPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final gridPaint = Paint()
      ..color = const Color(0xFF00E5FF).withValues(alpha: 0.045)
      ..strokeWidth = 1.0;

    final circuitPaint = Paint()
      ..color = const Color(0xFF0052FF).withValues(alpha: 0.09)
      ..strokeWidth = 1.5;

    final nodePaint = Paint()
      ..color = const Color(0xFF00E5FF).withValues(alpha: 0.25)
      ..style = PaintingStyle.fill;

    final crosshairPaint = Paint()
      ..color = const Color(0xFF00E5FF).withValues(alpha: 0.15)
      ..strokeWidth = 1.0;

    const step = 36.0;

    // Draw Cyber Grid Lines
    for (double x = 0; x < size.width; x += step) {
      canvas.drawLine(Offset(x, 0), Offset(x, size.height), gridPaint);
    }

    for (double y = 0; y < size.height; y += step) {
      canvas.drawLine(Offset(0, y), Offset(size.width, y), gridPaint);
    }

    // Draw Security Nodes & Crosshair Marks at Intersection Coordinates
    for (double x = step * 2; x < size.width; x += step * 4) {
      for (double y = step * 2; y < size.height; y += step * 5) {
        // Central Node Dot
        canvas.drawCircle(Offset(x, y), 2.0, nodePaint);

        // Security Crosshair Hairlines
        canvas.drawLine(Offset(x - 5, y), Offset(x + 5, y), crosshairPaint);
        canvas.drawLine(Offset(x, y - 5), Offset(x, y + 5), crosshairPaint);
      }
    }

    // Draw Horizontal & Vertical Digital Circuit Lines
    canvas.drawLine(
      const Offset(0, 140),
      Offset(size.width * 0.7, 140),
      circuitPaint,
    );
    canvas.drawLine(
      Offset(size.width * 0.7, 140),
      Offset(size.width * 0.7 + 30, 170),
      circuitPaint,
    );

    canvas.drawLine(
      Offset(size.width * 0.3, size.height - 180),
      Offset(size.width, size.height - 180),
      circuitPaint,
    );
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}
