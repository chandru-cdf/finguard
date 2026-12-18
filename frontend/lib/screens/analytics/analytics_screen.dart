import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/analytics_provider.dart';
import '../../theme/colors.dart';
import '../../widgets/finguard_app_bar.dart';
import '../../widgets/finguard_card.dart';
import '../../widgets/status_badge.dart';
import '../../widgets/stat_card.dart';
import '../reports/audit_report_screen.dart';

/// Detailed Financial Analytics & Forensic Dashboard Screen
class AnalyticsScreen extends StatefulWidget {
  const AnalyticsScreen({super.key});

  @override
  State<AnalyticsScreen> createState() => _AnalyticsScreenState();
}

class _AnalyticsScreenState extends State<AnalyticsScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadAnalyticsData();
    });
  }

  Future<void> _loadAnalyticsData() async {
    final analyticsProvider = Provider.of<AnalyticsProvider>(context, listen: false);
    await analyticsProvider.fetchCompanyDashboard();
  }

  @override
  Widget build(BuildContext context) {
    final analytics = Provider.of<AnalyticsProvider>(context);
    final summary = analytics.companySummary;
    final riskDist = analytics.riskDistribution;
    final anomalies = analytics.anomalySummary;

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      appBar: const FinGuardAppBar(
        title: 'Analytics',
        showActions: true,
      ),
      body: analytics.isLoading
          ? const Center(
              child: CircularProgressIndicator(color: AppColors.cyan),
            )
          : RefreshIndicator(
              onRefresh: _loadAnalyticsData,
              color: AppColors.cyan,
              backgroundColor: AppColors.darkSurface,
              child: SingleChildScrollView(
                physics: const AlwaysScrollableScrollPhysics(),
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    // Section 1: Risk Distribution Breakdown
                    _buildSectionTitle('Risk Distribution'),
                    const SizedBox(height: 10),
                    if (riskDist != null)
                      FinGuardCard(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                const Text(
                                  'Risk Breakdown',
                                  style: TextStyle(
                                    color: Colors.white,
                                    fontSize: 15,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                                Text(
                                  'Total Scanned: ${riskDist.total}',
                                  style: const TextStyle(
                                    color: AppColors.textSecondary,
                                    fontSize: 12,
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 16),

                            // Multi-segment progress bar
                            ClipRRect(
                              borderRadius: BorderRadius.circular(6),
                              child: SizedBox(
                                height: 12,
                                child: Row(
                                  children: [
                                    if (riskDist.lowPct > 0)
                                      Expanded(
                                        flex: (riskDist.lowPct * 10).toInt(),
                                        child: Container(color: AppColors.verified),
                                      ),
                                    if (riskDist.mediumPct > 0)
                                      Expanded(
                                        flex: (riskDist.mediumPct * 10).toInt(),
                                        child: Container(color: AppColors.pending),
                                      ),
                                    if (riskDist.highPct > 0)
                                      Expanded(
                                        flex: (riskDist.highPct * 10).toInt(),
                                        child: Container(color: AppColors.highRisk),
                                      ),
                                    if (riskDist.total == 0)
                                      Expanded(
                                        child: Container(color: AppColors.darkBorder),
                                      ),
                                  ],
                                ),
                              ),
                            ),
                            const SizedBox(height: 16),

                            // Risk legend tiles
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceAround,
                              children: [
                                _buildLegendItem('Low', '${riskDist.low}', AppColors.verified),
                                _buildLegendItem('Medium', '${riskDist.medium}', AppColors.pending),
                                _buildLegendItem('High', '${riskDist.high}', AppColors.highRisk),
                              ],
                            ),
                          ],
                        ),
                      )
                    else
                      const FinGuardCard(
                        child: Text(
                          'No risk analysis data recorded yet.',
                          style: TextStyle(color: AppColors.textSecondary, fontSize: 13),
                        ),
                      ),

                    const SizedBox(height: 24),

                    // Section 2: Anomaly & Forensic Indicators
                    _buildSectionTitle('Anomaly & Forensic Indicators'),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: StatCard(
                            title: 'Anomalies',
                            value: '${anomalies?.anomaliesDetected ?? 0}',
                            icon: Icons.warning_amber_rounded,
                            iconColor: AppColors.pending,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: StatCard(
                            title: 'Duplicates',
                            value: '${anomalies?.duplicateInvoices ?? 0}',
                            icon: Icons.copy_rounded,
                            iconColor: AppColors.highRisk,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    Row(
                      children: [
                        Expanded(
                          child: StatCard(
                            title: 'Tax Discrepancies',
                            value: '${anomalies?.taxInconsistencies ?? 0}',
                            icon: Icons.receipt_long_rounded,
                            iconColor: AppColors.violet,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: StatCard(
                            title: 'High Risk Scans',
                            value: '${summary?.highRiskDocuments ?? 0}',
                            icon: Icons.shield_outlined,
                            iconColor: AppColors.highRisk,
                          ),
                        ),
                      ],
                    ),

                    const SizedBox(height: 24),

                    // Section 3: Blockchain Integrity
                    _buildSectionTitle('Blockchain Integrity'),
                    const SizedBox(height: 10),
                    FinGuardCard(
                      child: Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.all(12),
                            decoration: BoxDecoration(
                              color: AppColors.violet.withValues(alpha: 0.15),
                              borderRadius: BorderRadius.circular(12),
                              border: Border.all(color: AppColors.violet.withValues(alpha: 0.3)),
                            ),
                            child: const Icon(
                              Icons.link_rounded,
                              color: AppColors.violet,
                              size: 24,
                            ),
                          ),
                          const SizedBox(width: 14),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const Text(
                                  'Ethereum Ledger Anchorage',
                                  style: TextStyle(
                                    color: Colors.white,
                                    fontSize: 14,
                                    fontWeight: FontWeight.bold,
                                  ),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  '${summary?.blockchainVerified ?? 0} documents anchored via SHA-256 smart contracts.',
                                  style: const TextStyle(
                                    color: AppColors.textSecondary,
                                    fontSize: 12,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          StatusBadge.fromStatus('Verified', isCompact: true),
                        ],
                      ),
                    ),

                    const SizedBox(height: 24),

                    // Section 4: Document Processing & Reports Summary
                    _buildSectionTitle('Audit Reports & Compliance'),
                    const SizedBox(height: 10),
                    FinGuardCard(
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => const AuditReportScreen(),
                          ),
                        );
                      },
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Row(
                            children: [
                              Container(
                                padding: const EdgeInsets.all(10),
                                decoration: BoxDecoration(
                                  color: AppColors.cyan.withValues(alpha: 0.15),
                                  borderRadius: BorderRadius.circular(10),
                                ),
                                child: const Icon(
                                  Icons.assignment_rounded,
                                  color: AppColors.cyan,
                                  size: 20,
                                ),
                              ),
                              const SizedBox(width: 12),
                              const Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    'Generated Audit Reports',
                                    style: TextStyle(
                                      color: Colors.white,
                                      fontSize: 14,
                                      fontWeight: FontWeight.bold,
                                    ),
                                  ),
                                  SizedBox(height: 2),
                                  Text(
                                    'Download official PDF compliance exports',
                                    style: TextStyle(
                                      color: AppColors.textSecondary,
                                      fontSize: 11,
                                    ),
                                  ),
                                ],
                              ),
                            ],
                          ),
                          const Icon(
                            Icons.chevron_right_rounded,
                            color: AppColors.cyan,
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 20),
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
        fontSize: 16,
        fontWeight: FontWeight.bold,
        letterSpacing: -0.2,
      ),
    );
  }

  Widget _buildLegendItem(String label, String count, Color color) {
    return Column(
      children: [
        Row(
          children: [
            Container(
              width: 8,
              height: 8,
              decoration: BoxDecoration(color: color, shape: BoxShape.circle),
            ),
            const SizedBox(width: 6),
            Text(
              label,
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
          ],
        ),
        const SizedBox(height: 4),
        Text(
          count,
          style: const TextStyle(
            color: Colors.white,
            fontSize: 14,
            fontWeight: FontWeight.bold,
          ),
        ),
      ],
    );
  }
}
