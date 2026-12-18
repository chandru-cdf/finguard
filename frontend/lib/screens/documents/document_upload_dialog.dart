import 'dart:io' show File;
import 'package:flutter/foundation.dart' show kIsWeb, Uint8List;
import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';
import 'package:provider/provider.dart';
import '../../providers/document_provider.dart';
import '../../providers/auth_provider.dart';
import '../../theme/colors.dart';

/// Modal dialog for uploading PDF and Image documents with live validation & progress UI
class DocumentUploadDialog extends StatefulWidget {
  const DocumentUploadDialog({super.key});

  @override
  State<DocumentUploadDialog> createState() => _DocumentUploadDialogState();
}

class _DocumentUploadDialogState extends State<DocumentUploadDialog> {
  final _formKey = GlobalKey<FormState>();
  final _titleController = TextEditingController();
  final _descriptionController = TextEditingController();

  String _selectedCategory = 'Financial Statements';
  PlatformFile? _pickedFile;
  String? _validationError;

  static const List<String> categories = [
    'Invoice',
    'GST Bills',
    'Financial Statements',
    'Insurance Claim Documents',
  ];

  static const int maxFileSizeBytes = 16 * 1024 * 1024; // 16 MB limit

  @override
  void dispose() {
    _titleController.dispose();
    _descriptionController.dispose();
    super.dispose();
  }

  /// Select file using file_picker
  Future<void> _pickFile() async {
    setState(() {
      _validationError = null;
    });

    try {
      final result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['pdf', 'png', 'jpg', 'jpeg', 'webp'],
        withData: true,
      );

      if (result != null && result.files.isNotEmpty) {
        final file = result.files.first;

        // Validate File Extension
        final ext = (file.extension ?? '').toLowerCase();
        final allowed = ['pdf', 'png', 'jpg', 'jpeg', 'webp'];
        if (!allowed.contains(ext)) {
          setState(() {
            _validationError = 'Unsupported file extension (.${file.extension}). Allowed formats: PDF, PNG, JPG, JPEG, WEBP.';
            _pickedFile = null;
          });
          return;
        }

        // Validate File Size
        if (file.size > maxFileSizeBytes) {
          final sizeMb = (file.size / (1024 * 1024)).toStringAsFixed(2);
          setState(() {
            _validationError = 'File size ($sizeMb MB) exceeds maximum allowed limit of 16 MB.';
            _pickedFile = null;
          });
          return;
        }

        setState(() {
          _pickedFile = file;
          if (_titleController.text.trim().isEmpty) {
            _titleController.text = file.name;
          }
        });
      }
    } catch (e) {
      setState(() {
        _validationError = 'Failed to select file: ${e.toString()}';
      });
    }
  }

  Future<void> _submitUpload() async {
    if (_pickedFile == null) {
      setState(() {
        _validationError = 'Please select a valid PDF or Image file to upload.';
      });
      return;
    }

    Uint8List? bytes = _pickedFile?.bytes;
    if (bytes == null && !kIsWeb && _pickedFile?.path != null && _pickedFile!.path!.isNotEmpty) {
      try {
        bytes = await File(_pickedFile!.path!).readAsBytes();
      } catch (e) {
        setState(() {
          _validationError = 'Error reading file bytes: $e';
        });
        return;
      }
    }

    if (bytes == null) {
      setState(() {
        _validationError = 'Unable to read file content. Please re-select the file.';
      });
      return;
    }

    if (!_formKey.currentState!.validate()) return;

    final documentProvider = Provider.of<DocumentProvider>(context, listen: false);
    final authProvider = Provider.of<AuthProvider>(context, listen: false);
    final companyId = authProvider.user?.companyId;

    final success = await documentProvider.uploadDocument(
      fileBytes: bytes,
      filename: _pickedFile!.name,
      category: _selectedCategory,
      title: _titleController.text.trim(),
      description: _descriptionController.text.trim(),
      companyId: companyId,
    );


    if (success && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Row(
            children: [
              Icon(Icons.check_circle_rounded, color: Colors.white),
              SizedBox(width: 10),
              Text('Document uploaded & SHA-256 hash verified successfully!'),
            ],
          ),
          backgroundColor: AppColors.success,
          behavior: SnackBarBehavior.floating,
        ),
      );
      Navigator.of(context).pop(true);
    }
  }

  String _formatSize(int bytes) {
    if (bytes < 1024 * 1024) {
      return '${(bytes / 1024).toStringAsFixed(1)} KB';
    }
    return '${(bytes / (1024 * 1024)).toStringAsFixed(2)} MB';
  }

  @override
  Widget build(BuildContext context) {
    final documentProvider = Provider.of<DocumentProvider>(context);
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Dialog(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
      backgroundColor: isDark ? AppColors.darkSurface : AppColors.surface,
      child: Container(
        padding: const EdgeInsets.all(28),
        constraints: const BoxConstraints(maxWidth: 520),
        child: SingleChildScrollView(
          child: Form(
            key: _formKey,
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Header Title Section
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: AppColors.primary.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(14),
                      ),
                      child: const Icon(Icons.cloud_upload_rounded, color: AppColors.primary, size: 26),
                    ),
                    const SizedBox(width: 14),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Upload Financial File',
                            style: TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                              letterSpacing: -0.3,
                              color: isDark ? Colors.white : AppColors.textPrimary,
                            ),
                          ),
                          const SizedBox(height: 2),
                          const Text(
                            'Supported formats: PDF, PNG, JPG, JPEG, WEBP (Max 16 MB)',
                            style: TextStyle(fontSize: 12, color: AppColors.textMuted),
                          ),
                        ],
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close_rounded),
                      onPressed: documentProvider.isUploading ? null : () => Navigator.pop(context),
                    ),
                  ],
                ),
                const SizedBox(height: 22),

                // Category Dropdown Selection
                const Text(
                  'Document Category *',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                DropdownButtonFormField<String>(
                  value: _selectedCategory,
                  decoration: InputDecoration(
                    prefixIcon: const Icon(Icons.category_rounded, size: 20, color: AppColors.primary),
                    contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
                  ),
                  items: categories.map((cat) {
                    IconData catIcon;
                    switch (cat) {
                      case 'Invoice':
                        catIcon = Icons.receipt_long_rounded;
                        break;
                      case 'GST Bills':
                        catIcon = Icons.request_quote_rounded;
                        break;
                      case 'Financial Statements':
                        catIcon = Icons.account_balance_wallet_rounded;
                        break;
                      case 'Insurance Claim Documents':
                        catIcon = Icons.health_and_safety_rounded;
                        break;
                      default:
                        catIcon = Icons.folder_rounded;
                    }
                    return DropdownMenuItem(
                      value: cat,
                      child: Row(
                        children: [
                          Icon(catIcon, size: 18, color: AppColors.secondary),
                          const SizedBox(width: 10),
                          Text(cat, style: const TextStyle(fontSize: 14)),
                        ],
                      ),
                    );
                  }).toList(),
                  onChanged: documentProvider.isUploading
                      ? null
                      : (val) {
                          if (val != null) setState(() => _selectedCategory = val);
                        },
                ),
                const SizedBox(height: 18),

                // Interactive File Selection Dropzone
                const Text(
                  'File Attachment *',
                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 8),
                InkWell(
                  onTap: documentProvider.isUploading ? null : _pickFile,
                  borderRadius: BorderRadius.circular(16),
                  child: Container(
                    padding: const EdgeInsets.all(20),
                    decoration: BoxDecoration(
                      color: _pickedFile != null
                          ? AppColors.primary.withValues(alpha: isDark ? 0.15 : 0.05)
                          : (isDark ? AppColors.darkCard : Colors.grey.shade50),
                      borderRadius: BorderRadius.circular(16),
                      border: Border.all(
                        color: _pickedFile != null ? AppColors.primary : (isDark ? AppColors.darkBorder : AppColors.border),
                        width: _pickedFile != null ? 1.8 : 1.0,
                      ),
                    ),
                    child: Row(
                      children: [
                        Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: _pickedFile != null
                                ? AppColors.primary.withValues(alpha: 0.15)
                                : Colors.grey.withValues(alpha: 0.12),
                            shape: BoxShape.circle,
                          ),
                          child: Icon(
                            _pickedFile == null
                                ? Icons.cloud_upload_outlined
                                : (_pickedFile!.extension?.toLowerCase() == 'pdf'
                                    ? Icons.picture_as_pdf_rounded
                                    : Icons.image_rounded),
                            color: _pickedFile != null ? AppColors.primary : AppColors.textMuted,
                            size: 28,
                          ),
                        ),
                        const SizedBox(width: 14),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                _pickedFile?.name ?? 'Tap to browse PDF or Image file',
                                style: TextStyle(
                                  fontSize: 14,
                                  fontWeight: _pickedFile != null ? FontWeight.bold : FontWeight.w600,
                                  color: isDark ? Colors.white : AppColors.textPrimary,
                                ),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                              const SizedBox(height: 2),
                              Text(
                                _pickedFile != null
                                    ? '${_formatSize(_pickedFile!.size)} • .${_pickedFile!.extension?.toUpperCase()}'
                                    : 'Select PDF, PNG, JPG, JPEG, WEBP up to 16 MB',
                                style: TextStyle(
                                  fontSize: 11,
                                  color: _pickedFile != null ? AppColors.primary : AppColors.textMuted,
                                ),
                              ),
                            ],
                          ),
                        ),
                        OutlinedButton(
                          onPressed: documentProvider.isUploading ? null : _pickFile,
                          style: OutlinedButton.styleFrom(
                            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                          ),
                          child: Text(_pickedFile == null ? 'Browse' : 'Change'),
                        ),
                      ],
                    ),
                  ),
                ),

                if (_validationError != null) ...[
                  const SizedBox(height: 10),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppColors.error.withValues(alpha: 0.08),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(color: AppColors.error.withValues(alpha: 0.3)),
                    ),
                    child: Row(
                      children: [
                        const Icon(Icons.error_outline_rounded, color: AppColors.error, size: 18),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            _validationError!,
                            style: const TextStyle(fontSize: 12, color: AppColors.error, fontWeight: FontWeight.w500),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
                const SizedBox(height: 18),

                // Document Title Input
                TextFormField(
                  controller: _titleController,
                  enabled: !documentProvider.isUploading,
                  decoration: InputDecoration(
                    labelText: 'Document Title *',
                    hintText: 'e.g. Q2 GST Return / Invoice #1024',
                    prefixIcon: const Icon(Icons.title_rounded, size: 20, color: AppColors.primary),
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
                  ),
                  validator: (val) {
                    if (val == null || val.trim().isEmpty) {
                      return 'Please enter a title for the document.';
                    }
                    return null;
                  },
                ),
                const SizedBox(height: 14),

                // Description Input
                TextFormField(
                  controller: _descriptionController,
                  enabled: !documentProvider.isUploading,
                  maxLines: 2,
                  decoration: InputDecoration(
                    labelText: 'Description / Audit Notes (Optional)',
                    hintText: 'Add additional context or transaction details...',
                    prefixIcon: const Icon(Icons.notes_rounded, size: 20, color: AppColors.primary),
                    border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
                  ),
                ),
                const SizedBox(height: 22),

                // Live Upload Progress Bar Indicator
                if (documentProvider.isUploading) ...[
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: AppColors.primary.withValues(alpha: 0.08),
                      borderRadius: BorderRadius.circular(14),
                      border: Border.all(color: AppColors.primary.withValues(alpha: 0.2)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Row(
                              children: [
                                SizedBox(
                                  width: 16,
                                  height: 16,
                                  child: CircularProgressIndicator(strokeWidth: 2),
                                ),
                                SizedBox(width: 10),
                                Text(
                                  'Uploading & SHA-256 Hashing...',
                                  style: TextStyle(fontSize: 13, fontWeight: FontWeight.bold),
                                ),
                              ],
                            ),
                            Text(
                              '${(documentProvider.uploadProgress * 100).toInt()}%',
                              style: const TextStyle(
                                fontSize: 14,
                                fontWeight: FontWeight.w800,
                                color: AppColors.primary,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        ClipRRect(
                          borderRadius: BorderRadius.circular(10),
                          child: LinearProgressIndicator(
                            value: documentProvider.uploadProgress,
                            minHeight: 8,
                            backgroundColor: Colors.grey.shade300,
                            valueColor: const AlwaysStoppedAnimation<Color>(AppColors.primary),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 18),
                ],

                if (documentProvider.errorMessage != null && !documentProvider.isUploading) ...[
                  Text(
                    documentProvider.errorMessage!,
                    style: const TextStyle(color: AppColors.error, fontSize: 12, fontWeight: FontWeight.w500),
                  ),
                  const SizedBox(height: 12),
                ],

                // Action Buttons
                Row(
                  mainAxisAlignment: MainAxisAlignment.end,
                  children: [
                    TextButton(
                      onPressed: documentProvider.isUploading ? null : () => Navigator.pop(context),
                      child: const Text('Cancel'),
                    ),
                    const SizedBox(width: 12),
                    ElevatedButton.icon(
                      onPressed: documentProvider.isUploading ? null : _submitUpload,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.primary,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 14),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
                      ),
                      icon: const Icon(Icons.cloud_upload_rounded, size: 18),
                      label: Text(documentProvider.isUploading ? 'Uploading...' : 'Upload File'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
