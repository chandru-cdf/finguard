import 'package:flutter/material.dart';
import '../../models/document_model.dart';
import '../../models/tax_compliance_model.dart';
import '../../services/tax_compliance_service.dart';
import '../../services/api_service.dart';
import '../../theme/colors.dart';

/// Clean Architecture Mobile Tax Compliance & GST Validation Screen (Phase 7)
class TaxComplianceScreen extends StatefulWidget {
  final DocumentModel document;

  const TaxComplianceScreen({super.key, required this.document});

  @override
  State<TaxComplianceScreen> createState() => _TaxComplianceScreenState();
}

class _TaxComplianceScreenState extends State<TaxComplianceScreen> {
  bool _isLoading = true;
  String? _error;
  TaxComplianceResult? _result;

  @override
  void initState() {
    super.initState();
    _fetchTaxValidation();
  }

  Future<void> _fetchTaxValidation() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final data = await TaxComplianceService.getTaxValidation(widget.document.id);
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
          _error = 'Failed to load tax validation data: ${e.toString()}';
          _isLoading = false;
        });
      }
    }
  }

  Future<void> _recheckTaxValidation() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final data = await TaxComplianceService.recheckTaxValidation(widget.document.id);
      if (mounted) {
        setState(() {
          _result = data;
          _isLoading = false;
        });
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Tax compliance re-validation completed successfully.'),
            backgroundColor: AppColors.success,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _error = 'Failed to re-check tax validation: ${e.toString()}';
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
        title: const Text('Tax Compliance & GST'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            tooltip: 'Re-validate Tax',
            onPressed: _recheckTaxValidation,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? _buildErrorView(isDark)
              : _result == null
                  ? const Center(child: Text('No Tax Compliance Data Available'))
                  : RefreshIndicator(
                      onRefresh: _fetchTaxValidation,
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.all(20),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            // Compliance Overall Status Header Banner
                            _buildComplianceHeaderCard(isDark),
                            const SizedBox(height: 20),

                            // GSTIN Validation Card
                            Text('GSTIN Format Validation',
                                style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: isDark ? Colors.white : AppColors.textPrimary)),
                            const SizedBox(height: 12),
                            _buildGstCard(isDark),
                            const SizedBox(height: 20),

                            // Financial Tax Math Verification Card
                            Text('Tax Calculation Verification',
                                style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: isDark ? Colors.white : AppColors.textPrimary)),
                            const SizedBox(height: 12),
                            _buildTaxMathCard(isDark),
                            const SizedBox(height: 20),

                            // Compliance Reason Explanation Card
                            Text('Compliance Findings & Audit Notes',
                                style: TextStyle(
                                    fontSize: 16,
                                    fontWeight: FontWeight.bold,
                                    color: isDark ? Colors.white : AppColors.textPrimary)),
                            const SizedBox(height: 12),
                            _buildReasonCard(isDark),
                            const SizedBox(height: 24),

                            // Action Button
                            SizedBox(
                              width: double.infinity,
                              height: 50,
                              child: ElevatedButton.icon(
                                onPressed: _recheckTaxValidation,
                                icon: const Icon(Icons.check_circle_outline_rounded),
                                label: const Text('Re-Validate Compliance Checks',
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

  Widget _buildComplianceHeaderCard(bool isDark) {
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
                  'COMPLIANCE RESULT',
                  style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.bold,
                    letterSpacing: 1.1,
                    color: res.statusColor,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  res.complianceStatus,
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

  Widget _buildGstCard(bool isDark) {
    final res = _result!;
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Extracted GSTIN:', style: TextStyle(fontSize: 13, color: AppColors.textMuted)),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: res.gstStatusColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Text(
                  res.gstStatus,
                  style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: res.gstStatusColor),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          SelectableText(
            res.gstNumber ?? 'Not Detected / Missing',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              fontFamily: 'monospace',
              color: res.gstNumber != null ? (isDark ? Colors.white : AppColors.textPrimary) : AppColors.error,
            ),
          ),
          const SizedBox(height: 10),
          Row(
            children: [
              Icon(
                res.gstStatus == 'Valid Format' ? Icons.check_circle_rounded : Icons.info_outline_rounded,
                size: 14,
                color: res.gstStatusColor,
              ),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  res.gstStatus == 'Valid Format'
                      ? 'Matches 15-character Indian GSTIN structure standard.'
                      : res.gstStatus == 'Missing GST'
                          ? 'No GSTIN pattern found in OCR extracted invoice text.'
                          : 'GSTIN format deviates from 15-character state/PAN structure.',
                  style: TextStyle(fontSize: 12, color: res.gstStatusColor),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildTaxMathCard(bool isDark) {
    final res = _result!;
    final isMathCorrect = res.taxCalculationStatus == 'Correct';
    final mathColor = isMathCorrect ? AppColors.success : (res.taxCalculationStatus == 'Incorrect' ? AppColors.error : AppColors.warning);

    return Container(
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
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Tax Calculation Math:', style: TextStyle(fontSize: 13, color: AppColors.textMuted)),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: mathColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Text(
                  res.taxCalculationStatus,
                  style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: mathColor),
                ),
              ),
            ],
          ),
          const Divider(height: 24),
          _buildAmountRow('Taxable Amount', res.taxableAmount, isDark),
          const SizedBox(height: 8),
          _buildAmountRow('CGST (Central Tax)', res.cgst, isDark),
          const SizedBox(height: 8),
          _buildAmountRow('SGST (State Tax)', res.sgst, isDark),
          const SizedBox(height: 8),
          _buildAmountRow('IGST (Integrated Tax)', res.igst, isDark),
          const Divider(height: 20),
          _buildAmountRow('Total Calculated Tax', res.totalTax, isDark, isBold: true),
          const SizedBox(height: 8),
          _buildAmountRow('Invoice Grand Total', res.invoiceTotal, isDark, isBold: true, isTotal: true),
        ],
      ),
    );
  }

  Widget _buildReasonCard(bool isDark) {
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
              Icon(Icons.notes_rounded, size: 18, color: res.statusColor),
              const SizedBox(width: 8),
              const Text('Compliance Findings & Reasons',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.bold)),
            ],
          ),
          const SizedBox(height: 10),
          Text(
            res.complianceReason.isNotEmpty ? res.complianceReason : 'No compliance anomalies detected.',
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

  Widget _buildAmountRow(String label, double? amount, bool isDark, {bool isBold = false, bool isTotal = false}) {
    final formatted = amount != null ? 'INR ${amount.toStringAsFixed(2)}' : 'N/A';
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(label,
            style: TextStyle(
              fontSize: isTotal ? 14 : 12,
              fontWeight: isBold ? FontWeight.bold : FontWeight.normal,
              color: isTotal ? AppColors.primary : (isDark ? Colors.grey[300] : AppColors.textPrimary),
            )),
        Text(formatted,
            style: TextStyle(
              fontSize: isTotal ? 15 : 13,
              fontWeight: isBold ? FontWeight.bold : FontWeight.w600,
              color: isTotal ? AppColors.primary : (isDark ? Colors.white : AppColors.textPrimary),
            )),
      ],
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
              onPressed: _fetchTaxValidation,
              icon: const Icon(Icons.refresh_rounded),
              label: const Text('Try Again'),
            ),
          ],
        ),
      ),
    );
  }
}
