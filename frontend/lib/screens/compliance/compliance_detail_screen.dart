import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/compliance_model.dart';
import '../../providers/document_provider.dart';
import '../../services/compliance_api_service.dart';
import '../../theme/colors.dart';
import '../documents/document_upload_screen.dart';

/// Clean Architecture Compliance Schedule Details & Submission Action Screen
class ComplianceDetailScreen extends StatefulWidget {
  final int scheduleId;
  final ComplianceScheduleModel? initialSchedule;

  const ComplianceDetailScreen({super.key, required this.scheduleId, this.initialSchedule});

  @override
  State<ComplianceDetailScreen> createState() => _ComplianceDetailScreenState();
}

class _ComplianceDetailScreenState extends State<ComplianceDetailScreen> {
  ComplianceScheduleModel? _schedule;
  bool _isLoading = true;
  bool _isSubmitting = false;

  @override
  void initState() {
    super.initState();
    _schedule = widget.initialSchedule;
    _fetchScheduleDetails();
  }

  Future<void> _fetchScheduleDetails() async {
    try {
      final res = await ComplianceApiService.getScheduleById(widget.scheduleId);
      if (mounted) {
        setState(() {
          _schedule = res;
          _isLoading = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _isLoading = false;
        });
      }
    }
  }

  Future<void> _handleDocumentSubmission() async {
    final docProvider = Provider.of<DocumentProvider>(context, listen: false);
    await docProvider.fetchDocuments();
    final docs = docProvider.documents;

    if (docs.isEmpty && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('No documents uploaded yet. Opening Upload Screen...'),
          behavior: SnackBarBehavior.floating,
        ),
      );
      Navigator.push(context, MaterialPageRoute(builder: (_) => const DocumentUploadScreen()))
          .then((_) => _fetchScheduleDetails());
      return;
    }

    if (!mounted) return;

    // Show dialog to select an uploaded document to link to this compliance schedule
    final selectedDocId = await showDialog<int>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Select Document to Submit'),
        content: SizedBox(
          width: double.maxFinite,
          child: ListView.builder(
            shrinkWrap: true,
            itemCount: docs.length,
            itemBuilder: (context, index) {
              final d = docs[index];
              return ListTile(
                leading: Icon(d.categoryIcon, color: d.categoryColor),
                title: Text(d.title, maxLines: 1, overflow: TextOverflow.ellipsis),
                subtitle: Text('${d.originalFilename} • ${d.formattedDate}'),
                onTap: () => Navigator.pop(ctx, d.id),
              );
            },
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
        ],
      ),
    );

    if (selectedDocId != null && mounted) {
      setState(() => _isSubmitting = true);
      try {
        final updated = await ComplianceApiService.submitDocumentForSchedule(widget.scheduleId, selectedDocId);
        if (mounted) {
          setState(() {
            _schedule = updated;
            _isSubmitting = false;
          });
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text('Document submitted successfully! Status: ${updated.status}'),
              backgroundColor: AppColors.success,
              behavior: SnackBarBehavior.floating,
            ),
          );
        }
      } catch (e) {
        if (mounted) {
          setState(() => _isSubmitting = false);
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text('Failed to submit document: ${e.toString()}'),
              backgroundColor: AppColors.error,
              behavior: SnackBarBehavior.floating,
            ),
          );
        }
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final sched = _schedule;
    final isDone = sched?.status == 'Completed' || sched?.status == 'Late Submission';

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.background,
      appBar: AppBar(
        title: const Text('Compliance Deadline'),
      ),
      body: _isLoading && sched == null
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Status Header Banner Card
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(20),
                    decoration: BoxDecoration(
                      color: isDark ? AppColors.darkCard : Colors.white,
                      borderRadius: BorderRadius.circular(18),
                      border: Border.all(
                        color: (sched?.statusColor ?? AppColors.primary).withValues(alpha: 0.4),
                        width: 1.5,
                      ),
                    ),
                    child: Column(
                      children: [
                        Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            color: (sched?.statusColor ?? AppColors.primary).withValues(alpha: 0.15),
                            shape: BoxShape.circle,
                          ),
                          child: Icon(sched?.statusIcon ?? Icons.event_note_rounded, size: 36, color: sched?.statusColor ?? AppColors.primary),
                        ),
                        const SizedBox(height: 12),
                        Text(
                          sched?.title ?? 'Compliance Schedule',
                          textAlign: TextAlign.center,
                          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                        ),
                        const SizedBox(height: 4),
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                          decoration: BoxDecoration(
                            color: (sched?.statusColor ?? AppColors.primary).withValues(alpha: 0.15),
                            borderRadius: BorderRadius.circular(12),
                          ),
                          child: Text(
                            sched?.status ?? 'Pending',
                            style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: sched?.statusColor ?? AppColors.primary),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 20),

                  // Submission Action Button
                  if (!isDone) ...[
                    SizedBox(
                      width: double.infinity,
                      height: 50,
                      child: ElevatedButton.icon(
                        onPressed: _isSubmitting ? null : _handleDocumentSubmission,
                        icon: _isSubmitting
                            ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                            : const Icon(Icons.upload_file_rounded, color: Colors.white),
                        label: Text(
                          _isSubmitting ? 'Submitting Document...' : 'Submit Document for Deadline',
                          style: const TextStyle(fontSize: 15, fontWeight: FontWeight.bold, color: Colors.white),
                        ),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.primary,
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                        ),
                      ),
                    ),
                    const SizedBox(height: 24),
                  ],

                  // Schedule Details Overview Card
                  Text('Compliance Schedule Overview', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: isDark ? Colors.white : AppColors.textPrimary)),
                  const SizedBox(height: 12),

                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: isDark ? AppColors.darkCard : Colors.white,
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
                    ),
                    child: Column(
                      children: [
                        _buildRow('Submission Type', sched?.submissionType ?? 'Quarterly Financials', isDark),
                        const Divider(height: 20),
                        _buildRow('Submission Deadline', sched?.formattedDeadline ?? 'N/A', isDark, isBold: true),
                        const Divider(height: 20),
                        _buildRow('Default Reminder (7 Days Prior)', sched?.formattedReminderDate ?? 'N/A', isDark),
                        const Divider(height: 20),
                        if ((sched?.daysOverdue ?? 0) > 0)
                          _buildRow('Days Overdue', '${sched?.daysOverdue} Day(s) Overdue', isDark, statusColor: AppColors.error)
                        else
                          _buildRow('Days Remaining', '${sched?.daysRemaining} Day(s) Left', isDark, statusColor: AppColors.success),
                      ],
                    ),
                  ),
                  const SizedBox(height: 20),

                  // System Penalty Information Card
                  if ((sched?.calculatedPenalty ?? 0) > 0 || (sched?.penaltyAmount ?? 0) > 0) ...[
                    Text('System Penalty Configuration', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: isDark ? Colors.white : AppColors.textPrimary)),
                    const SizedBox(height: 12),
                    Container(
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: isDark ? AppColors.darkCard : Colors.white,
                        borderRadius: BorderRadius.circular(16),
                        border: Border.all(color: AppColors.warning.withValues(alpha: 0.4)),
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          _buildRow('Configured Penalty Type', sched?.penaltyType ?? 'None', isDark),
                          const Divider(height: 20),
                          _buildRow('Calculated Penalty Amount', '₹${sched?.calculatedPenalty.toStringAsFixed(2)}', isDark, statusColor: AppColors.error),
                          const SizedBox(height: 10),
                          Text(
                            sched?.penaltyDisclaimer ?? 'System-configured penalty (not verified government fine)',
                            style: const TextStyle(fontSize: 11, fontStyle: FontStyle.italic, color: AppColors.textMuted),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 20),
                  ],

                  // Submitted Document Information Card
                  if (sched?.documentId != null) ...[
                    Text('Submitted Document File', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: isDark ? Colors.white : AppColors.textPrimary)),
                    const SizedBox(height: 12),
                    Container(
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: isDark ? AppColors.darkCard : Colors.white,
                        borderRadius: BorderRadius.circular(16),
                        border: Border.all(color: AppColors.success.withValues(alpha: 0.4)),
                      ),
                      child: Column(
                        children: [
                          _buildRow('Document ID', '#${sched?.documentId}', isDark),
                          const Divider(height: 20),
                          _buildRow('Filename', sched?.documentName ?? 'Uploaded Document', isDark),
                          const Divider(height: 20),
                          _buildRow('Submission Timestamp', sched?.submittedAt != null ? sched!.submittedAt!.toIso8601String().substring(0, 19).replaceFirst('T', ' ') : 'N/A', isDark),
                        ],
                      ),
                    ),
                  ],
                ],
              ),
            ),
    );
  }

  Widget _buildRow(String label, String value, bool isDark, {bool isBold = false, Color? statusColor}) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(label, style: const TextStyle(fontSize: 12, color: AppColors.textMuted)),
        Text(value, style: TextStyle(fontSize: 13, fontWeight: isBold ? FontWeight.bold : FontWeight.w600, color: statusColor ?? (isDark ? Colors.white : AppColors.textPrimary))),
      ],
    );
  }
}
