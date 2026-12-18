import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../theme/colors.dart';
import 'dashboard/company_dashboard.dart';
import 'dashboard/auditor_dashboard.dart';
import 'documents/documents_screen.dart';
import 'analytics/analytics_screen.dart';
import 'settings/settings_screen.dart';
import 'login/login_screen.dart';
import '../widgets/cyber_security_background.dart';

/// Primary FinGuard Navigation Shell with Final 4-Tab Bottom Navigation
class MainMobileShell extends StatefulWidget {
  final int initialIndex;

  const MainMobileShell({super.key, this.initialIndex = 0});

  @override
  State<MainMobileShell> createState() => _MainMobileShellState();
}

class _MainMobileShellState extends State<MainMobileShell> {
  late int _currentIndex;

  @override
  void initState() {
    super.initState();
    _currentIndex = widget.initialIndex;

    WidgetsBinding.instance.addPostFrameCallback((_) {
      final authProvider = Provider.of<AuthProvider>(context, listen: false);
      if (!authProvider.isAuthenticated) {
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (_) => const LoginScreen()),
          (route) => false,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final role = authProvider.userRole;

    final pages = _buildPagesForRole(role);

    // Safeguard index out of bounds
    if (_currentIndex >= pages.length) {
      _currentIndex = 0;
    }

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      body: CyberSecurityBackground(
        child: SafeArea(
          bottom: false,
          child: IndexedStack(
            index: _currentIndex,
            children: pages,
          ),
        ),
      ),
      bottomNavigationBar: Container(
        decoration: const BoxDecoration(
          color: AppColors.darkSurface,
          border: Border(
            top: BorderSide(
              color: AppColors.darkBorder,
              width: 1.0,
            ),
          ),
          boxShadow: [
            BoxShadow(
              color: AppColors.cardShadow,
              blurRadius: 16,
              offset: Offset(0, -3),
            ),
          ],
        ),
        child: BottomNavigationBar(
          currentIndex: _currentIndex,
          onTap: (index) {
            setState(() {
              _currentIndex = index;
            });
          },
          type: BottomNavigationBarType.fixed,
          backgroundColor: Colors.transparent,
          selectedItemColor: AppColors.cyan,
          unselectedItemColor: AppColors.textSecondary,
          selectedLabelStyle: const TextStyle(fontSize: 11, fontWeight: FontWeight.bold),
          unselectedLabelStyle: const TextStyle(fontSize: 11, fontWeight: FontWeight.w500),
          elevation: 0,
          items: const [
            BottomNavigationBarItem(
              icon: Icon(Icons.home_rounded),
              activeIcon: Icon(Icons.home_rounded, color: AppColors.cyan),
              label: 'Home',
            ),
            BottomNavigationBarItem(
              icon: Icon(Icons.description_rounded),
              activeIcon: Icon(Icons.description_rounded, color: AppColors.cyan),
              label: 'Documents',
            ),
            BottomNavigationBarItem(
              icon: Icon(Icons.bar_chart_rounded),
              activeIcon: Icon(Icons.bar_chart_rounded, color: AppColors.cyan),
              label: 'Analytics',
            ),
            BottomNavigationBarItem(
              icon: Icon(Icons.settings_rounded),
              activeIcon: Icon(Icons.settings_rounded, color: AppColors.cyan),
              label: 'Settings',
            ),
          ],
        ),
      ),
    );
  }

  List<Widget> _buildPagesForRole(String role) {
    if (role == 'Auditor') {
      return [
        const AuditorDashboard(),
        const DocumentsScreen(filterStatus: 'Pending'),
        const AnalyticsScreen(),
        const SettingsScreen(),
      ];
    }

    // Default & Company role
    return [
      const CompanyDashboard(),
      const DocumentsScreen(),
      const AnalyticsScreen(),
      const SettingsScreen(),
    ];
  }
}
