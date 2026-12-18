import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/auth_provider.dart';
import 'admin_dashboard.dart';
import 'auditor_dashboard.dart';
import '../main_mobile_shell.dart';

/// Legacy MainDashboardScreen redirecting cleanly to the Mobile Shell
class MainDashboardScreen extends StatelessWidget {
  const MainDashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final role = authProvider.userRole;

    switch (role) {
      case 'Auditor':
        return const AuditorDashboard();
      case 'Admin':
        return const AdminDashboard();
      case 'Company':
      default:
        return const MainMobileShell();
    }
  }
}
