import 'package:flutter/material.dart';
import '../../models/document_model.dart';
import '../../models/fraud_model.dart';
import '../../services/fraud_api_service.dart';
import '../../theme/colors.dart';
import '../documents/document_detail_screen.dart';
import '../ocr/ocr_result_screen.dart';
import '../auditor/auditor_review_screen.dart';

/// Phase 6 Mobile Fraud Alert & Risk Assessment Screen
class FraudAlertScreen extends StatefulWidget {
  final DocumentModel? document;

  const FraudAlertScreen({super.key, this.document});

  @override
  State<FraudAlertScreen> createState() => _FraudAlertScreenState();
}

class _FraudAlertScreenState extends State<FraudAlertScreen> {
  bool _isLoading = true;
  bool _isReprocessing = false;
  String? _errorMessage;
  FraudResultModel? _fraudResult;

  @override
  void initState() {
    super.initState();
    _loadFraudData();
  }

  Future<void> _loadFraudData() async {
    final docId = widget.document?.id ?? 1;
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      final res = await FraudApiService.getFraudResult(docId);
      setState(() {
        _fraudResult = res;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _errorMessage = e.toString();
        _isLoading = false;
      });
    }
  }

  Future<void> _reprocessFraudAnalysis() async {
    final docId = widget.document?.id ?? 1;
    setState(() {
      _isReprocessing = true;
    });

    try {
      final res = await FraudApiService.reprocessFraudAnalysis(docId);
      setState(() {
        _fraudResult = res;
        _isReprocessing = false;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Fraud analysis reprocessed successfully!'),
            backgroundColor: AppColors.success,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      setState(() {
        _isReprocessing = false;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Reprocessing failed: $e'),
            backgroundColor: AppColors.error,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final docTitle = widget.document?.title ?? _fraudResult?.documentTitle ?? 'Invoice Document';

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.background,
      appBar: AppBar(
        title: const Text('Fraud & Risk Assessment'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            tooltip: 'Reprocess Fraud Analysis',
            onPressed: _isReprocessing ? null : _reprocessFraudAnalysis,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _errorMessage != null
              ? _buildErrorView(isDark)
              : SingleChildScrollView(
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Header Card Banner with Score Gauge
                      _buildHeaderRiskCard(isDark, docTitle),
                      const SizedBox(height: 20),

                      // Indicators Grid (Duplicate, Tax Consistency, Anomaly Status)
                      _buildIndicatorsSection(isDark),
                      const SizedBox(height: 20),

                      // Detection Reasons Section
                      Text(
                        'Detection Reasons & Risk Factors',
                        style: TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                          color: isDark ? Colors.white : AppColors.textPrimary,
                        ),
                      ),
                      const SizedBox(height: 12),
                      _buildReasonsList(isDark),
                      const SizedBox(height: 24),

                      // Action Toolbar Buttons
                      _buildActionButtons(context, isDark),
                    ],
                  ),
                ),
    );
  }

  Widget _buildErrorView(bool isDark) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.warning_amber_rounded, size: 64, color: AppColors.error),
            const SizedBox(height: 16),
            const Text(
              'Analysis Retrieval Error',
              style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(
              _errorMessage ?? 'Failed to load risk assessment.',
              textAlign: TextAlign.center,
              style: TextStyle(color: isDark ? AppColors.textMuted : AppColors.textSecondary),
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: _loadFraudData,
              icon: const Icon(Icons.refresh_rounded),
              label: const Text('Retry Analysis'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildHeaderRiskCard(bool isDark, String docTitle) {
    final res = _fraudResult!;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(18),
        border: Border.all(color: res.riskColor.withValues(alpha: 0.4), width: 1.5),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: isDark ? 0.2 : 0.04),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                decoration: BoxDecoration(
                  color: res.riskColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: res.riskColor.withValues(alpha: 0.4)),
                ),
                child: Text(
                  '${res.riskLevel.toUpperCase()} RISK • ${res.fraudStatus.toUpperCase()}',
                  style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: res.riskColor),
                ),
              ),
              Text(
                'ML Model: ${res.modelVersion}',
                style: const TextStyle(fontSize: 11, color: AppColors.textMuted),
              ),
            ],
          ),
          const SizedBox(height: 16),

          // Score Gauge Meter
          Stack(
            alignment: Alignment.center,
            children: [
              SizedBox(
                width: 110,
                height: 110,
                child: CircularProgressIndicator(
                  value: (res.riskPercentage / 100).clamp(0.0, 1.0),
                  strokeWidth: 10,
                  backgroundColor: isDark ? Colors.grey.shade800 : Colors.grey.shade200,
                  valueColor: AlwaysStoppedAnimation<Color>(res.riskColor),
                ),
              ),
              Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    '${res.riskPercentage}',
                    style: TextStyle(fontSize: 30, fontWeight: FontWeight.bold, color: res.riskColor),
                  ),
                  const Text(
                    'Risk Score',
                    style: TextStyle(fontSize: 10, color: AppColors.textMuted, fontWeight: FontWeight.w600),
                  ),
                ],
              ),
            ],
          ),
          const SizedBox(height: 16),

          Text(
            docTitle,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: TextStyle(fontSize: 17, fontWeight: FontWeight.bold, color: isDark ? Colors.white : AppColors.textPrimary),
          ),
          const SizedBox(height: 4),
          Text(
            'Isolation Forest Anomaly Score: ${(res.anomalyScore * 100).toStringAsFixed(1)}%',
            style: const TextStyle(fontSize: 12, color: AppColors.textMuted),
          ),
        ],
      ),
    );
  }

  Widget _buildIndicatorsSection(bool isDark) {
    final res = _fraudResult!;

    return Row(
      children: [
        Expanded(
          child: _buildChipCard(
            label: 'Duplicate Check',
            value: res.duplicateFlag ? 'Duplicate Found' : 'Unique Invoice',
            icon: res.duplicateFlag ? Icons.copy_rounded : Icons.check_circle_outline_rounded,
            color: res.duplicateFlag ? AppColors.error : AppColors.success,
            isDark: isDark,
          ),
        ),
        const SizedBox(width: 10),
        Expanded(
          child: _buildChipCard(
            label: 'Tax Consistency',
            value: res.taxMismatchFlag ? 'Tax Mismatch' : 'Verified Math',
            icon: res.taxMismatchFlag ? Icons.warning_amber_rounded : Icons.verified_rounded,
            color: res.taxMismatchFlag ? AppColors.warning : AppColors.success,
            isDark: isDark,
          ),
        ),
      ],
    );
  }

  Widget _buildChipCard({
    required String label,
    required String value,
    required IconData icon,
    required Color color,
    required bool isDark,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withValues(alpha: 0.3)),
      ),
      child: Row(
        children: [
          Icon(icon, color: color, size: 18),
          const SizedBox(width: 8),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(label, style: const TextStyle(fontSize: 10, color: AppColors.textMuted)),
                const SizedBox(height: 2),
                Text(
                  value,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: color),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildReasonsList(bool isDark) {
    final res = _fraudResult!;
    if (res.fraudReasons.isEmpty) {
      return Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: isDark ? AppColors.darkCard : Colors.white,
          borderRadius: BorderRadius.circular(12),
        ),
        child: const Text('No anomalous patterns detected.', style: TextStyle(fontSize: 13, color: AppColors.success)),
      );
    }

    return Column(
      children: res.fraudReasons.map((reason) {
        final isWarning = !reason.toLowerCase().contains('standard') && !reason.toLowerCase().contains('verified');
        final color = isWarning ? AppColors.error : AppColors.success;
        final icon = isWarning ? Icons.warning_amber_rounded : Icons.check_circle_rounded;

        return Container(
          margin: const EdgeInsets.only(bottom: 10),
          padding: const EdgeInsets.all(14),
          decoration: BoxDecoration(
            color: isDark ? AppColors.darkCard : Colors.white,
            borderRadius: BorderRadius.circular(14),
            border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
          ),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(color: color.withValues(alpha: 0.12), borderRadius: BorderRadius.circular(8)),
                child: Icon(icon, color: color, size: 20),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      reason,
                      style: TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.bold,
                        color: isDark ? Colors.white : AppColors.textPrimary,
                        height: 1.3,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        );
      }).toList(),
    );
  }

  Widget _buildActionButtons(BuildContext context, bool isDark) {
    return Column(
      children: [
        if (widget.document != null) ...[
          SizedBox(
            width: double.infinity,
            height: 48,
            child: ElevatedButton.icon(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (_) => AuditorReviewScreen(document: widget.document!)),
                );
              },
              icon: const Icon(Icons.gavel_rounded),
              label: const Text('Submit for Auditor Review'),
              style: ElevatedButton.styleFrom(backgroundColor: AppColors.primary),
            ),
          ),
          const SizedBox(height: 10),
          Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(builder: (_) => OcrResultScreen(document: widget.document!)),
                    );
                  },
                  icon: const Icon(Icons.document_scanner_rounded),
                  label: const Text('View OCR Data'),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(builder: (_) => DocumentDetailScreen(document: widget.document!)),
                    );
                  },
                  icon: const Icon(Icons.description_outlined),
                  label: const Text('View Details'),
                ),
              ),
            ],
          ),
        ],
      ],
    );
  }
}
