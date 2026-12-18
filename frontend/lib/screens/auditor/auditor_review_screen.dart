import 'package:flutter/material.dart';
import '../../models/document_model.dart';
import '../../services/fraud_api_service.dart';
import '../../theme/colors.dart';
import '../ocr/ocr_result_screen.dart';
import '../fraud/fraud_alert_screen.dart';

/// Professional Mobile Auditor Review & Compliance Sign-Off Screen
class AuditorReviewScreen extends StatefulWidget {
  final DocumentModel document;

  const AuditorReviewScreen({super.key, required this.document});

  @override
  State<AuditorReviewScreen> createState() => _AuditorReviewScreenState();
}

class _AuditorReviewScreenState extends State<AuditorReviewScreen> {
  final TextEditingController _remarksController = TextEditingController();
  bool _isSubmitting = false;

  @override
  void dispose() {
    _remarksController.dispose();
    super.dispose();
  }

  Future<void> _submitDecision(String status) async {
    setState(() {
      _isSubmitting = true;
    });

    try {
      await FraudApiService.submitAuditorReview(
        widget.document.id,
        status,
        _remarksController.text.trim(),
      );

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Document audit review decision set to "$status".'),
            backgroundColor: status == 'Approved'
                ? AppColors.success
                : (status == 'Rejected' ? AppColors.error : AppColors.warning),
            behavior: SnackBarBehavior.floating,
          ),
        );
        Navigator.pop(context);
      }
    } catch (e) {
      setState(() {
        _isSubmitting = false;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Failed to record review: $e'), backgroundColor: AppColors.error),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final doc = widget.document;

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.background,
      appBar: AppBar(
        title: const Text('Auditor Compliance Inspection'),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Document Summary Card
            Container(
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
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Expanded(
                        child: Text(
                          doc.title,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: doc.statusColor.withValues(alpha: 0.15),
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Text(doc.status, style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: doc.statusColor)),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Text('Company: ${doc.companyName ?? 'FinGuard Partner'}', style: const TextStyle(fontSize: 13, color: AppColors.textMuted)),
                  Text('Uploaded On: ${doc.formattedDate}', style: const TextStyle(fontSize: 12, color: AppColors.textMuted)),
                ],
              ),
            ),
            const SizedBox(height: 20),

            // Quick Audit Inspection Modules List
            Text('Audit Verification Modules', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: isDark ? Colors.white : AppColors.textPrimary)),
            const SizedBox(height: 12),

            _buildTile('1. Inspect OCR Financial Extraction', 'Check extracted invoice #, GSTIN & tax amounts', Icons.document_scanner_rounded, const Color(0xFF6366F1), () {
              Navigator.push(context, MaterialPageRoute(builder: (_) => OcrResultScreen(document: doc)));
            }, isDark),
            const SizedBox(height: 10),

            _buildTile('2. Inspect ML Fraud & Risk Score', 'Review Isolation Forest anomaly score & risk rules', Icons.warning_amber_rounded, AppColors.error, () {
              Navigator.push(context, MaterialPageRoute(builder: (_) => FraudAlertScreen(document: doc)));
            }, isDark),
            const SizedBox(height: 20),

            // Auditor Remarks Text Field
            Text('Auditor Sign-Off Remarks', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: isDark ? Colors.white : AppColors.textPrimary)),
            const SizedBox(height: 8),
            TextFormField(
              controller: _remarksController,
              maxLines: 3,
              decoration: const InputDecoration(
                hintText: 'Enter compliance notes, observations, or reasons for rejection...',
              ),
            ),
            const SizedBox(height: 80),
          ],
        ),
      ),
      bottomNavigationBar: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
        decoration: BoxDecoration(
          color: isDark ? AppColors.darkSurface : Colors.white,
          border: Border(top: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.border)),
        ),
        child: Row(
          children: [
            Expanded(
              child: OutlinedButton(
                onPressed: _isSubmitting ? null : () => _submitDecision('Request Correction'),
                style: OutlinedButton.styleFrom(foregroundColor: AppColors.warning),
                child: const Text('Correction', style: TextStyle(fontSize: 12)),
              ),
            ),
            const SizedBox(width: 8),
            Expanded(
              child: ElevatedButton(
                onPressed: _isSubmitting ? null : () => _submitDecision('Rejected'),
                style: ElevatedButton.styleFrom(backgroundColor: AppColors.error),
                child: const Text('Reject', style: TextStyle(fontSize: 12)),
              ),
            ),
            const SizedBox(width: 8),
            Expanded(
              child: ElevatedButton(
                onPressed: _isSubmitting ? null : () => _submitDecision('Approved'),
                style: ElevatedButton.styleFrom(backgroundColor: AppColors.success),
                child: const Text('Approve', style: TextStyle(fontSize: 12)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTile(String title, String subtitle, IconData icon, Color color, VoidCallback onTap, bool isDark) {
    return Container(
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: ListTile(
        onTap: onTap,
        leading: Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(color: color.withValues(alpha: 0.12), borderRadius: BorderRadius.circular(10)),
          child: Icon(icon, color: color, size: 22),
        ),
        title: Text(title, style: TextStyle(fontWeight: FontWeight.bold, fontSize: 13, color: isDark ? Colors.white : AppColors.textPrimary)),
        subtitle: Text(subtitle, style: const TextStyle(fontSize: 11, color: AppColors.textMuted)),
        trailing: const Icon(Icons.chevron_right_rounded, color: AppColors.textMuted),
      ),
    );
  }
}