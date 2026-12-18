import 'package:flutter/material.dart';
import '../../models/document_model.dart';
import '../../models/report_model.dart';
import '../../services/report_api_service.dart';
import '../../theme/colors.dart';

/// Professional Mobile Audit Report Screen (Phase 9)
class AuditReportScreen extends StatefulWidget {
  final DocumentModel? document;

  const AuditReportScreen({super.key, this.document});

  @override
  State<AuditReportScreen> createState() => _AuditReportScreenState();
}

class _AuditReportScreenState extends State<AuditReportScreen> {
  bool _isLoading = true;
  bool _isGenerating = false;
  AuditReportModel? _latestReport;
  List<AuditReportModel> _allReports = [];

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  Future<void> _loadData() async {
    setState(() => _isLoading = true);
    try {
      if (widget.document != null) {
        _latestReport = await ReportApiService.fetchLatestDocumentReport(widget.document!.id);
      }
      _allReports = await ReportApiService.fetchReports();
    } catch (_) {}
    if (mounted) {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _generateReport() async {
    final docId = widget.document?.id ?? (_allReports.isNotEmpty ? _allReports.first.documentId : null);
    if (docId == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please select or upload a document first.'), behavior: SnackBarBehavior.floating),
      );
      return;
    }

    setState(() => _isGenerating = true);
    try {
      final report = await ReportApiService.generateAuditReport(docId);
      setState(() {
        _latestReport = report;
        _isGenerating = false;
      });
      _loadData();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Audit Report #${report.id} generated successfully! Result: ${report.overallResult}'),
            backgroundColor: report.overallResultColor,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      setState(() => _isGenerating = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error generating report: $e'), backgroundColor: AppColors.error, behavior: SnackBarBehavior.floating),
        );
      }
    }
  }

  void _downloadOrViewPdf(AuditReportModel report) {
    final downloadUrl = ReportApiService.getReportDownloadUrl(report.id);
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text('Downloading Audit Report PDF... URL: $downloadUrl'),
        backgroundColor: AppColors.primary,
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.background,
      appBar: AppBar(
        title: const Text('Automated Audit Report'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            onPressed: _loadData,
            tooltip: 'Refresh Reports',
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Generation Banner / Action Card
                  _buildGenerationHeaderCard(isDark),
                  const SizedBox(height: 20),

                  // Latest Audit Report Detailed Card (If available)
                  if (_latestReport != null) ...[
                    _buildReportSummaryCard(context, _latestReport!, isDark),
                    const SizedBox(height: 24),
                  ],

                  // History Section Header
                  Text(
                    'Audit Report History',
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                      color: isDark ? Colors.white : AppColors.textPrimary,
                    ),
                  ),
                  const SizedBox(height: 12),

                  if (_allReports.isEmpty)
                    _buildEmptyReportsCard(isDark)
                  else
                    ListView.separated(
                      shrinkWrap: true,
                      physics: const NeverScrollableScrollPhysics(),
                      itemCount: _allReports.length,
                      separatorBuilder: (_, __) => const SizedBox(height: 12),
                      itemBuilder: (ctx, idx) {
                        return _buildReportHistoryItem(context, _allReports[idx], isDark);
                      },
                    ),
                ],
              ),
            ),
    );
  }

  Widget _buildGenerationHeaderCard(bool isDark) {
    final docTitle = widget.document?.title ?? 'Financial Invoice Document';
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: AppColors.primary.withValues(alpha: 0.12),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: const Icon(Icons.analytics_rounded, color: AppColors.primary, size: 24),
              ),
              const SizedBox(width: 14),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      docTitle,
                      style: const TextStyle(fontSize: 15, fontWeight: FontWeight.bold),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 2),
                    Text(
                      widget.document != null ? 'Doc ID #${widget.document!.id} • Phase 1–8 Analyzed' : 'Select document to generate report',
                      style: const TextStyle(fontSize: 12, color: AppColors.textMuted),
                    ),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          SizedBox(
            width: double.infinity,
            child: ElevatedButton.icon(
              onPressed: _isGenerating ? null : _generateReport,
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 14),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
              ),
              icon: _isGenerating
                  ? const SizedBox(width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                  : const Icon(Icons.description_rounded, size: 20),
              label: Text(
                _isGenerating ? 'Generating PDF Report...' : 'Generate Audit Report (PDF)',
                style: const TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildReportSummaryCard(BuildContext context, AuditReportModel report, bool isDark) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: report.overallResultColor.withValues(alpha: 0.5), width: 1.5),
        boxShadow: [
          BoxShadow(color: report.overallResultColor.withValues(alpha: 0.08), blurRadius: 12, offset: const Offset(0, 4)),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header Badge Row
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('AUDIT REPORT #${report.id}', style: const TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: AppColors.textMuted)),
                  const SizedBox(height: 2),
                  Text(report.companyName ?? 'FinGuard Audit System', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                ],
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                decoration: BoxDecoration(
                  color: report.overallResultColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: report.overallResultColor, width: 1),
                ),
                child: Text(
                  report.overallResult,
                  style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: report.overallResultColor),
                ),
              ),
            ],
          ),
          const Divider(height: 24),

          // Metrics Grid: Risk Score & Level
          Row(
            children: [
              Expanded(
                child: _buildMetricTile(
                  'Risk Score',
                  '${report.riskScore.toStringAsFixed(1)} / 100',
                  report.riskLevelColor,
                  Icons.shield_rounded,
                  isDark,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _buildMetricTile(
                  'Risk Level',
                  report.riskLevel,
                  report.riskLevelColor,
                  Icons.warning_amber_rounded,
                  isDark,
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),

          // Key Observations
          if (report.observations.isNotEmpty) ...[
            const Text('System Observations:', style: TextStyle(fontSize: 13, fontWeight: FontWeight.bold)),
            const SizedBox(height: 6),
            ...report.observations.map((obs) => Padding(
                  padding: const EdgeInsets.only(bottom: 4),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Icon(Icons.check_circle_outline_rounded, size: 14, color: AppColors.primary),
                      const SizedBox(width: 8),
                      Expanded(child: Text(obs, style: const TextStyle(fontSize: 12, height: 1.3))),
                    ],
                  ),
                )),
            const SizedBox(height: 14),
          ],

          // Recommendations
          if (report.recommendations.isNotEmpty) ...[
            const Text('Actionable Recommendations:', style: TextStyle(fontSize: 13, fontWeight: FontWeight.bold)),
            const SizedBox(height: 6),
            ...report.recommendations.map((rec) => Padding(
                  padding: const EdgeInsets.only(bottom: 4),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Icon(Icons.arrow_right_rounded, size: 16, color: AppColors.secondary),
                      const SizedBox(width: 4),
                      Expanded(child: Text(rec, style: const TextStyle(fontSize: 12, height: 1.3, fontWeight: FontWeight.w500))),
                    ],
                  ),
                )),
            const SizedBox(height: 16),
          ],

          // PDF Actions
          Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () => _downloadOrViewPdf(report),
                  icon: const Icon(Icons.picture_as_pdf_rounded, size: 18),
                  label: const Text('View PDF'),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: ElevatedButton.icon(
                  onPressed: () => _downloadOrViewPdf(report),
                  icon: const Icon(Icons.download_rounded, size: 18),
                  label: const Text('Download'),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildMetricTile(String title, String value, Color color, IconData icon, bool isDark) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkBackground : AppColors.background,
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title, style: const TextStyle(fontSize: 11, color: AppColors.textMuted)),
                const SizedBox(height: 2),
                Text(value, style: TextStyle(fontSize: 13, fontWeight: FontWeight.bold, color: color)),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyReportsCard(bool isDark) {
    return Container(
      padding: const EdgeInsets.all(24),
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: const Column(
        children: [
          Icon(Icons.assignment_turned_in_rounded, size: 44, color: AppColors.textMuted),
          SizedBox(height: 10),
          Text('No Audit Reports Generated Yet', style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold)),
          SizedBox(height: 4),
          Text('Click "Generate Audit Report" above to create a PDF audit report.', style: TextStyle(fontSize: 12, color: AppColors.textMuted), textAlign: TextAlign.center),
        ],
      ),
    );
  }

  Widget _buildReportHistoryItem(BuildContext context, AuditReportModel r, bool isDark) {
    return Container(
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
        leading: Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            color: r.overallResultColor.withValues(alpha: 0.12),
            borderRadius: BorderRadius.circular(10),
          ),
          child: Icon(Icons.assessment_rounded, color: r.overallResultColor, size: 22),
        ),
        title: Text(r.documentTitle ?? 'Audit Report #${r.id}', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
        subtitle: Text(
          'Result: ${r.overallResult} • Risk: ${r.riskLevel} (${r.riskScore.toStringAsFixed(1)})',
          style: TextStyle(fontSize: 11, color: r.overallResultColor, fontWeight: FontWeight.w600),
        ),
        trailing: IconButton(
          icon: const Icon(Icons.download_rounded, color: AppColors.primary),
          onPressed: () => _downloadOrViewPdf(r),
        ),
        onTap: () {
          setState(() {
            _latestReport = r;
          });
        },
      ),
    );
  }
}
