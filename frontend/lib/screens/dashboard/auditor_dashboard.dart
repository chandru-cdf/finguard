import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/auth_provider.dart';
import '../../providers/document_provider.dart';
import '../../providers/analytics_provider.dart';
import '../../theme/colors.dart';
import '../../widgets/finguard_app_bar.dart';
import '../../widgets/finguard_card.dart';
import '../../widgets/stat_card.dart';
import '../../widgets/document_card.dart';
import '../documents/document_detail_screen.dart';
import '../documents/documents_screen.dart';
import '../reports/audit_report_screen.dart';

/// Clean Modern FinTech Auditor Dashboard
class AuditorDashboard extends StatefulWidget {
  const AuditorDashboard({super.key});

  @override
  State<AuditorDashboard> createState() => _AuditorDashboardState();
}

class _AuditorDashboardState extends State<AuditorDashboard> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _refreshAuditorDashboard();
    });
  }

  Future<void> _refreshAuditorDashboard() async {
    final docProvider = Provider.of<DocumentProvider>(context, listen: false);
    final analyticsProvider = Provider.of<AnalyticsProvider>(context, listen: false);

    await docProvider.fetchDocuments();
    await analyticsProvider.fetchAuditorDashboard();
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final docProvider = Provider.of<DocumentProvider>(context);
    final analyticsProvider = Provider.of<AnalyticsProvider>(context);

    final user = authProvider.user;
    final docs = docProvider.documents;
    final auditorSummary = analyticsProvider.auditorSummary;

    final pendingCount = auditorSummary?.pendingReviews ??
        docs.where((d) => d.status.toLowerCase() == 'pending').length;
    final verifiedCount = auditorSummary?.reviewedDocuments ??
        docs.where((d) => d.status.toLowerCase() == 'verified').length;
    final highRiskCount = auditorSummary?.highRiskDocuments ??
        docs.where((d) => d.riskLevel.toLowerCase() == 'high').length;
    final totalDocs = docs.length;

    // Filter pending/high-risk documents for priority queue
    final priorityDocs = docs
        .where((d) => d.status.toLowerCase() == 'pending' || d.riskLevel.toLowerCase() == 'high')
        .take(5)
        .toList();

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      appBar: const FinGuardAppBar(
        title: 'FinGuard Audit Portal',
        showActions: true,
      ),
      body: RefreshIndicator(
        onRefresh: _refreshAuditorDashboard,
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
                'Auditor Portal',
                style: const TextStyle(
                  color: AppColors.cyan,
                  fontSize: 12,
                  fontWeight: FontWeight.bold,
                  letterSpacing: 0.6,
                ),
              ),
              const SizedBox(height: 2),
              Text(
                user?.fullName ?? 'Compliance Auditor',
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 20,
                  fontWeight: FontWeight.bold,
                  letterSpacing: -0.3,
                ),
              ),
              const SizedBox(height: 4),
              const Text(
                'Financial verification & forensic audit queue',
                style: TextStyle(
                  color: AppColors.textMuted,
                  fontSize: 12,
                ),
              ),

              const SizedBox(height: 20),

              // Overview Cards Grid
              _buildSectionTitle('AUDIT OVERVIEW'),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: StatCard(
                      title: 'Total Submissions',
                      value: '$totalDocs',
                      icon: Icons.folder_rounded,
                      iconColor: AppColors.cyan,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: StatCard(
                      title: 'Verified',
                      value: '$verifiedCount',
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
                      value: '$highRiskCount',
                      icon: Icons.warning_amber_rounded,
                      iconColor: AppColors.highRisk,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: StatCard(
                      title: 'Pending Review',
                      value: '$pendingCount',
                      icon: Icons.access_time_rounded,
                      iconColor: AppColors.pending,
                    ),
                  ),
                ],
              ),

              const SizedBox(height: 24),

              // Priority Review Queue Section
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  _buildSectionTitle('DOCUMENTS REQUIRING REVIEW'),
                  TextButton(
                    onPressed: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => const DocumentsScreen(filterStatus: 'Pending'),
                        ),
                      );
                    },
                    style: TextButton.styleFrom(
                      padding: EdgeInsets.zero,
                      minimumSize: const Size(0, 0),
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    child: const Text(
                      'View All',
                      style: TextStyle(
                        color: AppColors.cyan,
                        fontSize: 12,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 10),

              if (docProvider.isLoading)
                const Center(
                  child: Padding(
                    padding: EdgeInsets.all(24.0),
                    child: CircularProgressIndicator(color: AppColors.cyan),
                  ),
                )
              else if (priorityDocs.isEmpty)
                const FinGuardCard(
                  child: Padding(
                    padding: EdgeInsets.all(16.0),
                    child: Center(
                      child: Text(
                        'No pending reviews in your queue.',
                        style: TextStyle(color: AppColors.textSecondary, fontSize: 13),
                      ),
                    ),
                  ),
                )
              else
                ListView.builder(
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  itemCount: priorityDocs.length,
                  itemBuilder: (ctx, idx) {
                    final doc = priorityDocs[idx];
                    return DocumentCard(
                      document: doc,
                      onTap: () {
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => DocumentDetailScreen(documentId: doc.id),
                          ),
                        );
                      },
                    );
                  },
                ),

              const SizedBox(height: 24),

              // Quick Actions for Auditors
              _buildSectionTitle('AUDITOR ACTIONS'),
              const SizedBox(height: 12),

              FinGuardCard(
                onTap: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const AuditReportScreen()),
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
                            Icons.picture_as_pdf_rounded,
                            color: AppColors.cyan,
                            size: 22,
                          ),
                        ),
                        const SizedBox(width: 12),
                        const Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Generate Official Audit Report',
                              style: TextStyle(
                                color: Colors.white,
                                fontSize: 14,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            SizedBox(height: 2),
                            Text(
                              'Export PDF reports with blockchain verification signatures',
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
                      Icons.arrow_forward_rounded,
                      color: AppColors.cyan,
                      size: 18,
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
        fontSize: 13,
        fontWeight: FontWeight.bold,
        letterSpacing: 0.5,
      ),
    );
  }
}
