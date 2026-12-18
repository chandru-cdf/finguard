import 'package:flutter/material.dart';
import '../../models/document_model.dart';
import '../../models/tampering_model.dart';
import '../../services/document_integrity_service.dart';
import '../../services/api_service.dart';
import '../../theme/colors.dart';

/// Clean Architecture Mobile Document Integrity & Forgery Detection Screen (Phase 8)
class DocumentIntegrityScreen extends StatefulWidget {
  final DocumentModel document;

  const DocumentIntegrityScreen({super.key, required this.document});

  @override
  State<DocumentIntegrityScreen> createState() => _DocumentIntegrityScreenState();
}

class _DocumentIntegrityScreenState extends State<DocumentIntegrityScreen> {
  bool _isLoading = true;
  String? _error;
  TamperingResult? _result;

  @override
  void initState() {
    super.initState();
    _fetchTamperingResult();
  }

  Future<void> _fetchTamperingResult() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final data = await DocumentIntegrityService.getTamperingResult(widget.document.id);
      if (mounted) {
        setState(() {
          _result = data;
          _isLoading = false;
        });
      }
    } on ApiException catch (e) {
      if (mounted) {
        setState(() {
          _error = e.message;
          _isLoading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = 'Failed to load tampering result: ${e.toString()}';
          _isLoading = false;
        });
      }
    }
  }

  Future<void> _reprocessTamperingAnalysis() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final data = await DocumentIntegrityService.reprocessTamperingAnalysis(widget.document.id);
      if (mounted) {
        setState(() {
          _result = data;
          _isLoading = false;
        });
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Document forensics re-analysis completed successfully.'),
            backgroundColor: AppColors.success,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = 'Failed to re-process tampering analysis: ${e.toString()}';
          _isLoading = false;
        });
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.background,
      appBar: AppBar(
        title: const Text('Document Integrity & Forensics'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            tooltip: 'Re-analyze Integrity',
            onPressed: _reprocessTamperingAnalysis,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? _buildErrorView(isDark)
              : _result == null
                  ? const Center(child: Text('No Forensics Analysis Available'))
                  : RefreshIndicator(
                      onRefresh: _fetchTamperingResult,
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.all(20),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            // Tampering Status Header Banner
                            _buildStatusHeaderCard(isDark),
                            const SizedBox(height: 20),

                            // Tampering Score Gauge & Meter Card
                            Text('Document Tampering Suspicion Score',
                                style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: isDark ? Colors.white : AppColors.textPrimary)),
                            const SizedBox(height: 12),
                            _buildScoreMeterCard(isDark),
                            const SizedBox(height: 20),

                            // Detected Tampering Indicators Card
                            Text('Detected Forensic Indicators',
                                style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: isDark ? Colors.white : AppColors.textPrimary)),
                            const SizedBox(height: 12),
                            _buildIndicatorsCard(isDark),
                            const SizedBox(height: 20),

                            // Analysis Summary & Recommendation Card
                            Text('Forensic Analysis Summary',
                                style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: isDark ? Colors.white : AppColors.textPrimary)),
                            const SizedBox(height: 12),
                            _buildSummaryCard(isDark),
                            const SizedBox(height: 24),

                            // Re-analyze Action Button
                            SizedBox(
                              width: double.infinity,
                              height: 50,
                              child: ElevatedButton.icon(
                                onPressed: _reprocessTamperingAnalysis,
                                icon: const Icon(Icons.document_scanner_rounded),
                                label: const Text('Re-Run Document Forensics',
                                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 15)),
                                style: ElevatedButton.styleFrom(
                                  backgroundColor: AppColors.primary,
                                  foregroundColor: Colors.white,
                                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
    );
  }

  Widget _buildStatusHeaderCard(bool isDark) {
    final res = _result!;
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: res.statusColor.withValues(alpha: 0.12),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: res.statusColor.withValues(alpha: 0.4), width: 1.5),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: res.statusColor,
              shape: BoxShape.circle,
            ),
            child: Icon(res.statusIcon, color: Colors.white, size: 30),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'DOCUMENT INTEGRITY STATUS',
                  style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 1.1,
                    color: res.statusColor,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  res.tamperingStatus,
                  style: TextStyle(
                    fontSize: 22,
                    fontWeight: FontWeight.bold,
                    color: res.statusColor,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Document #${widget.document.id} • ${widget.document.title}',
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 12, color: AppColors.textMuted),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildScoreMeterCard(bool isDark) {
    final res = _result!;
    final score = res.tamperingScore;
    final progress = (score / 100.0).clamp(0.0, 1.0);

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Tampering Suspicion Score', style: TextStyle(fontSize: 13, color: AppColors.textMuted)),
              Text(
                '$score / 100',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                  color: res.statusColor,
                ),
              ),
            ],
          ),
          const SizedBox(height: 14),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 12,
              backgroundColor: isDark ? Colors.grey[800] : Colors.grey[200],
              valueColor: AlwaysStoppedAnimation<Color>(res.statusColor),
            ),
          ),
          const SizedBox(height: 12),
          const Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('0 (Genuine)', style: TextStyle(fontSize: 11, color: AppColors.textMuted)),
              Text('30 (Low)', style: TextStyle(fontSize: 11, color: AppColors.textMuted)),
              Text('70 (Suspicious)', style: TextStyle(fontSize: 11, color: AppColors.textMuted)),
              Text('100 (High)', style: TextStyle(fontSize: 11, color: AppColors.textMuted)),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildIndicatorsCard(bool isDark) {
    final res = _result!;
    final indicators = res.detectedIndicators;

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: indicators.isEmpty
          ? const Text('No suspicious tampering indicators detected.',
              style: TextStyle(fontSize: 13, color: AppColors.success))
          : Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: indicators.map((indicator) {
                final isClean = indicator.contains('No obvious digital');
                return Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Icon(
                        isClean ? Icons.check_circle_rounded : Icons.warning_amber_rounded,
                        size: 18,
                        color: isClean ? AppColors.success : res.statusColor,
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Text(
                          indicator,
                          style: TextStyle(
                            fontSize: 13,
                            height: 1.3,
                            color: isDark ? Colors.grey[300] : AppColors.textPrimary,
                          ),
                        ),
                      ),
                    ],
                  ),
                );
              }).toList(),
            ),
    );
  }

  Widget _buildSummaryCard(bool isDark) {
    final res = _result!;
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(16),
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
              Icon(Icons.analytics_rounded, size: 18, color: res.statusColor),
              const SizedBox(width: 8),
              const Text('Forensics Summary & Recommendation',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.bold)),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            res.analysisSummary.isNotEmpty ? res.analysisSummary : 'Digital forensics complete.',
            style: TextStyle(
              fontSize: 13,
              height: 1.4,
              color: isDark ? Colors.grey[300] : AppColors.textPrimary,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildErrorView(bool isDark) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline_rounded, size: 48, color: AppColors.error),
            const SizedBox(height: 16),
            Text(_error ?? 'Unknown error', textAlign: TextAlign.center, style: const TextStyle(fontSize: 15)),
            const SizedBox(height: 20),
            ElevatedButton.icon(
              onPressed: _fetchTamperingResult,
              icon: const Icon(Icons.refresh_rounded),
              label: const Text('Try Again'),
            ),
          ],
        ),
      ),
    );
  }
}
