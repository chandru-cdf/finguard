import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/auth_provider.dart';
import '../../providers/document_provider.dart';
import '../../providers/analytics_provider.dart';
import '../../theme/colors.dart';
import '../../widgets/finguard_app_bar.dart';
import '../../widgets/finguard_card.dart';
import '../../widgets/stat_card.dart';
import '../documents/document_upload_screen.dart';
import '../reports/audit_report_screen.dart';
import '../analytics/analytics_screen.dart';

/// Simplified Premium FinTech Home Dashboard for Company Users
class CompanyDashboard extends StatefulWidget {
  const CompanyDashboard({super.key});

  @override
  State<CompanyDashboard> createState() => _CompanyDashboardState();
}

class _CompanyDashboardState extends State<CompanyDashboard> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _refreshDashboard();
    });
  }

  Future<void> _refreshDashboard() async {
    final authProvider = Provider.of<AuthProvider>(context, listen: false);
    final docProvider = Provider.of<DocumentProvider>(context, listen: false);
    final analyticsProvider = Provider.of<AnalyticsProvider>(context, listen: false);

    await docProvider.fetchDocuments(companyId: authProvider.user?.companyId);
    await analyticsProvider.fetchCompanyDashboard();
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final docProvider = Provider.of<DocumentProvider>(context);
    final analytics = Provider.of<AnalyticsProvider>(context);

    final user = authProvider.user;
    final companyName = user?.companyName ?? 'FinGuard Enterprise Corp';
    final summary = analytics.companySummary;
    final riskDist = analytics.riskDistribution;

    // Calculate Primary Dashboard Metrics
    final totalDocs = summary?.totalDocuments ?? docProvider.documents.length;
    final verifiedDocs = summary?.verifiedDocuments ??
        docProvider.documents.where((d) => d.status.toLowerCase() == 'verified').length;
    final highRiskDocs = summary?.highRiskDocuments ??
        docProvider.documents.where((d) => d.riskLevel.toLowerCase() == 'high').length;
    final pendingDocs = docProvider.documents
        .where((d) => d.status.toLowerCase() == 'pending')
        .length;

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      appBar: const FinGuardAppBar(
        title: 'FinGuard',
        showActions: true,
      ),
      body: RefreshIndicator(
        onRefresh: _refreshDashboard,
        color: AppColors.cyan,
        backgroundColor: AppColors.darkSurface,
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Welcome Header
              Text(
                'Welcome back,',
                style: const TextStyle(
                  color: AppColors.textSecondary,
                  fontSize: 13,
                ),
              ),
              const SizedBox(height: 2),
              Text(
                companyName,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 20,
                  fontWeight: FontWeight.bold,
                  letterSpacing: -0.3,
                ),
              ),
              const SizedBox(height: 4),
              const Text(
                'Your compliance and audit overview',
                style: TextStyle(
                  color: AppColors.textMuted,
                  fontSize: 12,
                ),
              ),

              const SizedBox(height: 20),

              // Stay Compliant Banner CTA
              FinGuardCard(
                backgroundColor: AppColors.darkSurface,
                borderColor: AppColors.cyan.withValues(alpha: 0.3),
                onTap: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const DocumentUploadScreen()),
                  );
                },
                child: Row(
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Container(
                                width: 8,
                                height: 8,
                                decoration: const BoxDecoration(
                                  color: AppColors.cyan,
                                  shape: BoxShape.circle,
                                ),
                              ),
                              const SizedBox(width: 6),
                              const Text(
                                'STAY COMPLIANT',
                                style: TextStyle(
                                  color: AppColors.cyan,
                                  fontSize: 11,
                                  fontWeight: FontWeight.bold,
                                  letterSpacing: 0.8,
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 8),
                          const Text(
                            'Upload your financial documents and keep your submissions up to date.',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 13,
                              height: 1.3,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(width: 12),
                    Container(
                      width: 42,
                      height: 42,
                      decoration: BoxDecoration(
                        color: AppColors.cyan.withValues(alpha: 0.15),
                        shape: BoxShape.circle,
                        border: Border.all(color: AppColors.cyan.withValues(alpha: 0.4)),
                      ),
                      child: const Icon(
                        Icons.arrow_forward_rounded,
                        color: AppColors.cyan,
                        size: 20,
                      ),
                    ),
                  ],
                ),
              ),

              const SizedBox(height: 24),

              // Audit Overview 4 Metric Cards
              _buildSectionTitle('AUDIT OVERVIEW'),
              const SizedBox(height: 12),

              Row(
                children: [
                  Expanded(
                    child: StatCard(
                      title: 'Total Documents',
                      value: '$totalDocs',
                      icon: Icons.description_rounded,
                      iconColor: AppColors.cyan,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: StatCard(
                      title: 'Verified',
                      value: '$verifiedDocs',
                      icon: Icons.check_circle_rounded,
                      iconColor: AppColors.verified,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: StatCard(
                      title: 'High Risk',
                      value: '$highRiskDocs',
                      icon: Icons.warning_amber_rounded,
                      iconColor: AppColors.highRisk,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: StatCard(
                      title: 'Pending',
                      value: '$pendingDocs',
                      icon: Icons.access_time_rounded,
                      iconColor: AppColors.pending,
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 24),

              // Risk Analysis Summary Card
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  _buildSectionTitle('RISK ANALYSIS'),
                  TextButton(
                    onPressed: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(builder: (_) => const AnalyticsScreen()),
                      );
                    },
                    style: TextButton.styleFrom(
                      padding: EdgeInsets.zero,
                      minimumSize: const Size(0, 0),
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    child: const Row(
                      children: [
                        Text(
                          'View Details',
                          style: TextStyle(
                            color: AppColors.cyan,
                            fontSize: 12,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        SizedBox(width: 2),
                        Icon(
                          Icons.arrow_forward_rounded,
                          color: AppColors.cyan,
                          size: 14,
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),

              FinGuardCard(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Risk Distribution Summary',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 14,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 12),

                    // Visual Progress Bar
                    ClipRRect(
                      borderRadius: BorderRadius.circular(6),
                      child: SizedBox(
                        height: 10,
                        child: Row(
                          children: [
                            Expanded(
                              flex: (riskDist?.lowPct ?? 33).toInt(),
                              child: Container(color: AppColors.verified),
                            ),
                            Expanded(
                              flex: (riskDist?.mediumPct ?? 33).toInt(),
                              child: Container(color: AppColors.pending),
                            ),
                            Expanded(
                              flex: (riskDist?.highPct ?? 34).toInt(),
                              child: Container(color: AppColors.highRisk),
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 14),

                    // Compact Low / Medium / High Legend
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceAround,
                      children: [
                        _buildRiskDot('Low', '${riskDist?.low ?? 0}', AppColors.verified),
                        _buildRiskDot('Medium', '${riskDist?.medium ?? 0}', AppColors.pending),
                        _buildRiskDot('High', '${riskDist?.high ?? 0}', AppColors.highRisk),
                      ],
                    ),
                  ],
                ),
              ),

              const SizedBox(height: 24),

              // Quick Actions (2 Clear Actions)
              _buildSectionTitle('QUICK ACTIONS'),
              const SizedBox(height: 12),

              Row(
                children: [
                  Expanded(
                    child: _buildQuickActionButton(
                      context,
                      label: 'Upload Document',
                      icon: Icons.cloud_upload_rounded,
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const DocumentUploadScreen()),
                        );
                      },
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: _buildQuickActionButton(
                      context,
                      label: 'View Reports',
                      icon: Icons.assessment_rounded,
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(builder: (_) => const AuditReportScreen()),
                        );
                      },
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 24),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSectionTitle(String title) {
    return Text(
      title,
      style: const TextStyle(
        color: Colors.white,
        fontSize: 13,
        fontWeight: FontWeight.bold,
        letterSpacing: 0.5,
      ),
    );
  }

  Widget _buildRiskDot(String label, String value, Color color) {
    return Row(
      children: [
        Container(
          width: 8,
          height: 8,
          decoration: BoxDecoration(color: color, shape: BoxShape.circle),
        ),
        const SizedBox(width: 6),
        Text(
          '$value $label',
          style: const TextStyle(
            color: Colors.white,
            fontSize: 12,
            fontWeight: FontWeight.w600,
          ),
        ),
      ],
    );
  }

  Widget _buildQuickActionButton(
    BuildContext context, {
    required String label,
    required IconData icon,
    required VoidCallback onTap,
  }) {
    return FinGuardCard(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 18),
      onTap: onTap,
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Row(
            children: [
              Icon(icon, color: AppColors.cyan, size: 20),
              const SizedBox(width: 10),
              Text(
                label,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 13,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          const Icon(
            Icons.arrow_forward_rounded,
            color: AppColors.cyan,
            size: 16,
          ),
        ],
      ),
    );
  }
}
