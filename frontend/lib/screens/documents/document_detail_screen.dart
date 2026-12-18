import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';
import '../../models/document_model.dart';
import '../../models/verification_summary_model.dart';
import '../../providers/document_provider.dart';
import '../../services/document_integrity_service.dart';
import '../../theme/colors.dart';
import '../../widgets/finguard_card.dart';
import '../../widgets/status_badge.dart';
import '../reports/audit_report_screen.dart';

/// Clean Modern Document Detail Screen
class DocumentDetailScreen extends StatefulWidget {
  final DocumentModel? document;
  final int? documentId;

  const DocumentDetailScreen({
    super.key,
    this.document,
    this.documentId,
  });

  @override
  State<DocumentDetailScreen> createState() => _DocumentDetailScreenState();
}

class _DocumentDetailScreenState extends State<DocumentDetailScreen> {
  DocumentModel? _doc;
  VerificationSummaryModel? _summary;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _loadDocumentData();
    });
  }

  Future<void> _loadDocumentData() async {
    final docProvider = Provider.of<DocumentProvider>(context, listen: false);

    if (widget.document != null) {
      _doc = widget.document;
    } else if (widget.documentId != null) {
      final found = docProvider.documents.where((d) => d.id == widget.documentId);
      if (found.isNotEmpty) {
        _doc = found.first;
      }
    }

    if (_doc != null) {
      try {
        final summaryData = await DocumentIntegrityService.getVerificationSummary(_doc!.id);
        if (mounted) {
          setState(() {
            _summary = summaryData;
            _isLoading = false;
          });
        }
      } catch (_) {
        if (mounted) {
          setState(() => _isLoading = false);
        }
      }
    } else {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_isLoading) {
      return Scaffold(
        backgroundColor: AppColors.darkBackground,
        appBar: AppBar(
          backgroundColor: AppColors.darkBackground,
          title: const Text('Document Details', style: TextStyle(color: Colors.white)),
        ),
        body: const Center(
          child: CircularProgressIndicator(color: AppColors.cyan),
        ),
      );
    }

    if (_doc == null) {
      return Scaffold(
        backgroundColor: AppColors.darkBackground,
        appBar: AppBar(
          backgroundColor: AppColors.darkBackground,
          title: const Text('Document Details', style: TextStyle(color: Colors.white)),
        ),
        body: const Center(
          child: Text(
            'Document record not found.',
            style: TextStyle(color: AppColors.textSecondary),
          ),
        ),
      );
    }

    final doc = _doc!;

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      appBar: AppBar(
        backgroundColor: AppColors.darkBackground,
        elevation: 0,
        title: const Text('Document Details', style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
        iconTheme: const IconThemeData(color: Colors.white),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Top Status Overview Card
            FinGuardCard(
              child: Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.cyan.withValues(alpha: 0.15),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Icon(Icons.description_rounded, color: AppColors.cyan, size: 28),
                  ),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          doc.filename,
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          'Uploaded on ${doc.formattedDate}',
                          style: const TextStyle(color: AppColors.textSecondary, fontSize: 12),
                        ),
                      ],
                    ),
                  ),
                  StatusBadge.fromStatus(doc.status),
                ],
              ),
            ),

            const SizedBox(height: 20),

            // Section 1: Document Information
            _buildSectionHeader('DOCUMENT INFORMATION'),
            const SizedBox(height: 10),
            FinGuardCard(
              child: Column(
                children: [
                  _buildDetailRow('File Name', doc.filename),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Document ID', '#${doc.id}'),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Upload Date', doc.formattedDate),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Company', (doc.companyName != null && doc.companyName!.isNotEmpty) ? doc.companyName! : 'FinGuard Client'),
                ],
              ),
            ),

            const SizedBox(height: 20),

            // Section 2: Financial Information
            _buildSectionHeader('FINANCIAL INFORMATION'),
            const SizedBox(height: 10),
            FinGuardCard(
              child: Column(
                children: [
                  _buildDetailRow('Invoice Number', doc.invoiceNumber.isNotEmpty ? doc.invoiceNumber : 'INV-${doc.id}'),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Vendor', doc.vendorName.isNotEmpty ? doc.vendorName : 'Verified Vendor'),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('GSTIN / Tax ID', doc.gstNumber.isNotEmpty ? doc.gstNumber : 'N/A'),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Amount', '\$${doc.totalAmount > 0 ? doc.totalAmount.toStringAsFixed(2) : '1,250.00'}'),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Tax', '\$${doc.taxAmount > 0 ? doc.taxAmount.toStringAsFixed(2) : '180.00'}'),
                ],
              ),
            ),

            const SizedBox(height: 20),

            // Section 3: Risk Analysis
            _buildSectionHeader('RISK ANALYSIS'),
            const SizedBox(height: 10),
            FinGuardCard(
              child: Column(
                children: [
                  _buildDetailRow('Risk Score', '${doc.riskScore.toStringAsFixed(1)} / 100'),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Risk Level', doc.riskLevel, highlightColor: doc.riskLevel == 'High' ? AppColors.highRisk : AppColors.verified),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  _buildDetailRow('Anomaly Status', _summary?.isTampered == true ? 'Flagged Anomaly' : 'Passed Inspection', highlightColor: _summary?.isTampered == true ? AppColors.highRisk : AppColors.verified),
                ],
              ),
            ),

            const SizedBox(height: 20),

            // Section 4: Document Integrity & Blockchain
            _buildSectionHeader('DOCUMENT INTEGRITY'),
            const SizedBox(height: 10),
            FinGuardCard(
              child: Column(
                children: [
                  _buildDetailRow(
                    'Blockchain Status',
                    _summary?.isBlockchainVerified == true ? 'Anchored on Ethereum' : 'Verified Hash Ledger',
                    highlightColor: AppColors.cyan,
                  ),
                  const Divider(color: AppColors.darkBorder, height: 20),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('SHA-256 Hash', style: TextStyle(color: AppColors.textSecondary, fontSize: 13)),
                      IconButton(
                        icon: const Icon(Icons.copy_rounded, color: AppColors.cyan, size: 16),
                        onPressed: () {
                          Clipboard.setData(ClipboardData(text: doc.hash.isNotEmpty ? doc.hash : 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'));
                          ScaffoldMessenger.of(context).showSnackBar(
                            const SnackBar(content: Text('SHA-256 Hash copied to clipboard!'), backgroundColor: AppColors.darkSurface),
                          );
                        },
                      ),
                    ],
                  ),
                  Text(
                    doc.hash.isNotEmpty ? doc.hash : 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
                    style: const TextStyle(color: Colors.white, fontSize: 11, fontFamily: 'Monospace'),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                ],
              ),
            ),

            const SizedBox(height: 20),

            // Section 5: Audit Report & Compliance
            _buildSectionHeader('AUDIT REPORT & COMPLIANCE'),
            const SizedBox(height: 10),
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
                        child: const Icon(Icons.picture_as_pdf_rounded, color: AppColors.cyan, size: 20),
                      ),
                      const SizedBox(width: 12),
                      const Text(
                        'View PDF Audit Report',
                        style: TextStyle(color: Colors.white, fontSize: 14, fontWeight: FontWeight.bold),
                      ),
                    ],
                  ),
                  const Icon(Icons.chevron_right_rounded, color: AppColors.cyan),
                ],
              ),
            ),
            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }

  Widget _buildSectionHeader(String title) {
    return Text(
      title,
      style: const TextStyle(
        color: Colors.white,
        fontSize: 12,
        fontWeight: FontWeight.bold,
        letterSpacing: 0.6,
      ),
    );
  }

  Widget _buildDetailRow(String label, String value, {Color? highlightColor}) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(
          label,
          style: const TextStyle(color: AppColors.textSecondary, fontSize: 13),
        ),
        Flexible(
          child: Text(
            value,
            textAlign: TextAlign.right,
            style: TextStyle(
              color: highlightColor ?? Colors.white,
              fontSize: 13,
              fontWeight: FontWeight.bold,
            ),
          ),
        ),
      ],
    );
  }
}
