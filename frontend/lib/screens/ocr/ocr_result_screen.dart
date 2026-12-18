import 'package:flutter/material.dart';
import '../../models/document_model.dart';
import '../../models/extracted_data.dart';
import '../../services/ocr_service.dart';
import '../../theme/colors.dart';
import '../../widgets/extracted_field_card.dart';

/// Phase 5 OCR Results & Data Verification Screen
class OcrResultScreen extends StatefulWidget {
  final DocumentModel document;

  const OcrResultScreen({super.key, required this.document});

  @override
  State<OcrResultScreen> createState() => _OcrResultScreenState();
}

class _OcrResultScreenState extends State<OcrResultScreen> {
  bool _isLoading = true;
  bool _isProcessingOcr = false;
  bool _isEditing = false;
  String? _errorMessage;

  ExtractedDataModel? _extractedData;
  late Map<String, String> _editFormState;

  @override
  void initState() {
    super.initState();
    _editFormState = {};
    _loadExtractedData();
  }

  Future<void> _loadExtractedData() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      final data = await OcrService.getExtractedData(widget.document.id);
      setState(() {
        _extractedData = data;
        _initEditFormState(data);
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _errorMessage = e.toString();
        _isLoading = false;
      });
    }
  }

  void _initEditFormState(ExtractedDataModel data) {
    _editFormState = {
      'invoice_number': data.invoiceNumber,
      'invoice_date': data.invoiceDate,
      'company_name': data.companyName,
      'vendor_name': data.vendorName,
      'customer_name': data.customerName,
      'gst_number': data.gstNumber,
      'pan_number': data.panNumber,
      'total_amount': data.totalAmount?.toString() ?? '',
      'taxable_amount': data.taxableAmount?.toString() ?? '',
      'cgst': data.cgst?.toString() ?? '',
      'sgst': data.sgst?.toString() ?? '',
      'igst': data.igst?.toString() ?? '',
      'total_tax': data.totalTax?.toString() ?? '',
      'billing_address': data.billingAddress,
      'shipping_address': data.shippingAddress,
    };
  }

  Future<void> _triggerReprocessOcr() async {
    setState(() {
      _isProcessingOcr = true;
    });

    try {
      final data = await OcrService.reprocessOcr(widget.document.id);
      setState(() {
        _extractedData = data;
        _initEditFormState(data);
        _isProcessingOcr = false;
      });

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('OCR reprocessing completed successfully!'),
            backgroundColor: AppColors.success,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      setState(() {
        _isProcessingOcr = false;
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

  Future<void> _saveManualCorrections() async {
    if (_extractedData == null) return;

    setState(() {
      _isLoading = true;
    });

    final payload = <String, dynamic>{};
    _editFormState.forEach((key, val) {
      if (key.contains('amount') || key == 'cgst' || key == 'sgst' || key == 'igst' || key == 'total_tax') {
        if (val.trim().isNotEmpty) {
          payload[key] = double.tryParse(val.trim());
        }
      } else {
        if (val.trim().isNotEmpty) {
          payload[key] = val.trim();
        }
      }
    });

    try {
      final updatedData = await OcrService.updateExtractedFields(widget.document.id, payload);
      setState(() {
        _extractedData = updatedData;
        _isEditing = false;
        _isLoading = false;
      });

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Manual corrections saved and audit trail logged!'),
            backgroundColor: AppColors.success,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to save corrections: $e'),
            backgroundColor: AppColors.error,
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    }
  }

  void _showRawTextModal() async {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (ctx) => DraggableScrollableSheet(
        initialChildSize: 0.75,
        maxChildSize: 0.95,
        minChildSize: 0.4,
        builder: (_, controller) {
          final isDark = Theme.of(context).brightness == Brightness.dark;
          return Container(
            padding: const EdgeInsets.all(24),
            decoration: BoxDecoration(
              color: isDark ? AppColors.darkSurface : Colors.white,
              borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Center(
                  child: Container(
                    width: 40,
                    height: 5,
                    decoration: BoxDecoration(
                      color: Colors.grey.shade400,
                      borderRadius: BorderRadius.circular(10),
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text(
                      'Raw OCR Text Output',
                      style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close_rounded),
                      onPressed: () => Navigator.pop(ctx),
                    ),
                  ],
                ),
                const Divider(),
                Expanded(
                  child: SingleChildScrollView(
                    controller: controller,
                    child: Container(
                      width: double.infinity,
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        color: isDark ? AppColors.darkCard : Colors.grey.shade100,
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(color: Colors.grey.shade300),
                      ),
                      child: SelectableText(
                        _extractedData?.rawText ?? 'No raw text available.',
                        style: TextStyle(
                          fontFamily: 'Courier',
                          fontSize: 13,
                          height: 1.4,
                          color: isDark ? Colors.grey.shade300 : Colors.grey.shade900,
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          );
        },
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: isDark ? AppColors.darkBackground : AppColors.background,
      appBar: AppBar(
        title: const Text('OCR Financial Extraction'),
        actions: [
          IconButton(
            icon: const Icon(Icons.description_outlined),
            tooltip: 'View Raw OCR Text',
            onPressed: _extractedData != null ? _showRawTextModal : null,
          ),
          IconButton(
            icon: const Icon(Icons.refresh_rounded),
            tooltip: 'Reprocess OCR',
            onPressed: _isProcessingOcr ? null : _triggerReprocessOcr,
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _errorMessage != null
              ? _buildErrorView(isDark)
              : _buildMainContent(isDark),
      bottomNavigationBar: _extractedData != null ? _buildBottomActionBar(isDark) : null,
    );
  }

  Widget _buildErrorView(bool isDark) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.error_outline_rounded, size: 64, color: AppColors.error),
            const SizedBox(height: 16),
            const Text(
              'OCR Extraction Failed',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(
              _errorMessage ?? 'Unknown error occurred.',
              textAlign: TextAlign.center,
              style: TextStyle(color: isDark ? AppColors.textMuted : AppColors.textSecondary),
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: _triggerReprocessOcr,
              icon: const Icon(Icons.refresh_rounded),
              label: const Text('Retry OCR Processing'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildMainContent(bool isDark) {
    final data = _extractedData!;

    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header Card with Status & Quality
          _buildHeaderCard(data, isDark),
          const SizedBox(height: 20),

          // Action Toolbar for Edit Mode Toggle
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Extracted Fields',
                style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: isDark ? Colors.white : AppColors.textPrimary,
                ),
              ),
              OutlinedButton.icon(
                onPressed: () {
                  setState(() {
                    _isEditing = !_isEditing;
                    if (!_isEditing) {
                      _initEditFormState(data);
                    }
                  });
                },
                icon: Icon(_isEditing ? Icons.close_rounded : Icons.edit_rounded, size: 16),
                label: Text(_isEditing ? 'Cancel Edit' : 'Edit Fields'),
              ),
            ],
          ),
          const SizedBox(height: 16),

          // Section 1: Document & Invoice Overview
          _buildSectionHeader('General Info', Icons.receipt_long_rounded, isDark),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Invoice Number',
            value: _isEditing ? (_editFormState['invoice_number'] ?? '') : data.invoiceNumber,
            icon: Icons.numbers_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['invoice_number'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Invoice Date',
            value: _isEditing ? (_editFormState['invoice_date'] ?? '') : data.invoiceDate,
            icon: Icons.calendar_today_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['invoice_date'] = val,
          ),
          const SizedBox(height: 20),

          // Section 2: Parties
          _buildSectionHeader('Parties & Entities', Icons.business_rounded, isDark),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Company Name',
            value: _isEditing ? (_editFormState['company_name'] ?? '') : data.companyName,
            icon: Icons.domain_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['company_name'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Vendor Name',
            value: _isEditing ? (_editFormState['vendor_name'] ?? '') : data.vendorName,
            icon: Icons.storefront_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['vendor_name'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Customer Name',
            value: _isEditing ? (_editFormState['customer_name'] ?? '') : data.customerName,
            icon: Icons.person_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['customer_name'] = val,
          ),
          const SizedBox(height: 20),

          // Section 3: Tax Identifiers
          _buildSectionHeader('Tax Identifiers', Icons.badge_rounded, isDark),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'GST Number',
            value: _isEditing ? (_editFormState['gst_number'] ?? '') : data.gstNumber,
            icon: Icons.verified_user_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['gst_number'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'PAN Number',
            value: _isEditing ? (_editFormState['pan_number'] ?? '') : data.panNumber,
            icon: Icons.credit_card_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['pan_number'] = val,
          ),
          const SizedBox(height: 20),

          // Section 4: Financial Amount Breakdown
          _buildSectionHeader('Financials & Taxes', Icons.account_balance_wallet_rounded, isDark),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Total Amount',
            value: _isEditing
                ? (_editFormState['total_amount'] ?? '')
                : (data.totalAmount != null ? '₹${data.totalAmount!.toStringAsFixed(2)}' : 'Not Found'),
            icon: Icons.attach_money_rounded,
            isEditing: _isEditing,
            isNumeric: true,
            onChanged: (val) => _editFormState['total_amount'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Taxable Amount',
            value: _isEditing
                ? (_editFormState['taxable_amount'] ?? '')
                : (data.taxableAmount != null ? '₹${data.taxableAmount!.toStringAsFixed(2)}' : 'Not Found'),
            icon: Icons.monetization_on_rounded,
            isEditing: _isEditing,
            isNumeric: true,
            onChanged: (val) => _editFormState['taxable_amount'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'CGST',
            value: _isEditing
                ? (_editFormState['cgst'] ?? '')
                : (data.cgst != null ? '₹${data.cgst!.toStringAsFixed(2)}' : 'Not Found'),
            icon: Icons.percent_rounded,
            isEditing: _isEditing,
            isNumeric: true,
            onChanged: (val) => _editFormState['cgst'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'SGST',
            value: _isEditing
                ? (_editFormState['sgst'] ?? '')
                : (data.sgst != null ? '₹${data.sgst!.toStringAsFixed(2)}' : 'Not Found'),
            icon: Icons.percent_rounded,
            isEditing: _isEditing,
            isNumeric: true,
            onChanged: (val) => _editFormState['sgst'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'IGST',
            value: _isEditing
                ? (_editFormState['igst'] ?? '')
                : (data.igst != null ? '₹${data.igst!.toStringAsFixed(2)}' : 'Not Found'),
            icon: Icons.percent_rounded,
            isEditing: _isEditing,
            isNumeric: true,
            onChanged: (val) => _editFormState['igst'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Total Tax',
            value: _isEditing
                ? (_editFormState['total_tax'] ?? '')
                : (data.totalTax != null ? '₹${data.totalTax!.toStringAsFixed(2)}' : 'Not Found'),
            icon: Icons.request_quote_rounded,
            isEditing: _isEditing,
            isNumeric: true,
            onChanged: (val) => _editFormState['total_tax'] = val,
          ),
          const SizedBox(height: 20),

          // Section 5: Addresses
          _buildSectionHeader('Addresses', Icons.location_on_rounded, isDark),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Billing Address',
            value: _isEditing ? (_editFormState['billing_address'] ?? '') : data.billingAddress,
            icon: Icons.home_work_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['billing_address'] = val,
          ),
          const SizedBox(height: 10),
          ExtractedFieldCard(
            label: 'Shipping Address',
            value: _isEditing ? (_editFormState['shipping_address'] ?? '') : data.shippingAddress,
            icon: Icons.local_shipping_rounded,
            isEditing: _isEditing,
            onChanged: (val) => _editFormState['shipping_address'] = val,
          ),
          const SizedBox(height: 80),
        ],
      ),
    );
  }

  Widget _buildSectionHeader(String title, IconData icon, bool isDark) {
    return Row(
      children: [
        Icon(icon, size: 20, color: AppColors.primary),
        const SizedBox(width: 8),
        Text(
          title,
          style: TextStyle(
            fontSize: 15,
            fontWeight: FontWeight.bold,
            color: isDark ? Colors.white70 : AppColors.textPrimary,
          ),
        ),
      ],
    );
  }

  Widget _buildHeaderCard(ExtractedDataModel data, bool isDark) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkCard : Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: isDark ? AppColors.darkBorder : AppColors.border),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: isDark ? 0.2 : 0.04),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Expanded(
                child: Text(
                  widget.document.originalFilename,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                ),
              ),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                decoration: BoxDecoration(
                  color: data.statusColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(12),
                  border: Border.all(color: data.statusColor.withValues(alpha: 0.4)),
                ),
                child: Text(
                  data.extractionStatus,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.bold,
                    color: data.statusColor,
                  ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),

          // Confidence & Quality Bar
          Row(
            children: [
              Text(
                'OCR Quality:',
                style: TextStyle(
                  fontSize: 13,
                  fontWeight: FontWeight.w600,
                  color: isDark ? AppColors.textMuted : AppColors.textSecondary,
                ),
              ),
              const SizedBox(width: 8),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                decoration: BoxDecoration(
                  color: data.qualityColor.withValues(alpha: 0.15),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  data.qualityLabel,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.bold,
                    color: data.qualityColor,
                  ),
                ),
              ),
              const Spacer(),
              Text(
                'Confidence: ${data.confidenceScore.toStringAsFixed(1)}%',
                style: const TextStyle(fontSize: 13, fontWeight: FontWeight.bold),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: (data.confidenceScore / 100).clamp(0.0, 1.0),
              minHeight: 8,
              backgroundColor: isDark ? Colors.grey.shade800 : Colors.grey.shade200,
              valueColor: AlwaysStoppedAnimation<Color>(data.qualityColor),
            ),
          ),

          if (data.isManuallyCorrected) ...[
            const SizedBox(height: 12),
            const Row(
              children: [
                Icon(Icons.published_with_changes_rounded, size: 16, color: AppColors.info),
                SizedBox(width: 6),
                Text(
                  'Manually corrected & verified by auditor',
                  style: TextStyle(fontSize: 12, fontStyle: FontStyle.italic, color: AppColors.info),
                ),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildBottomActionBar(bool isDark) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
      decoration: BoxDecoration(
        color: isDark ? AppColors.darkSurface : Colors.white,
        border: Border(top: BorderSide(color: isDark ? AppColors.darkBorder : AppColors.border)),
      ),
      child: Row(
        children: [
          Expanded(
            child: OutlinedButton.icon(
              onPressed: _showRawTextModal,
              icon: const Icon(Icons.code_rounded),
              label: const Text('View Raw Text'),
            ),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: ElevatedButton.icon(
              onPressed: _isEditing ? _saveManualCorrections : _triggerReprocessOcr,
              icon: Icon(_isEditing ? Icons.save_rounded : Icons.sync_rounded),
              label: Text(_isEditing ? 'Save Edits' : 'Reprocess OCR'),
              style: ElevatedButton.styleFrom(
                backgroundColor: _isEditing ? AppColors.success : AppColors.primary,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
