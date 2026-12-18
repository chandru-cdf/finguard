import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/document_provider.dart';
import '../../providers/auth_provider.dart';
import '../../theme/colors.dart';
import '../../widgets/finguard_app_bar.dart';
import '../../widgets/document_card.dart';
import 'document_upload_screen.dart';
import 'document_detail_screen.dart';

/// Clean Modern Documents Screen
class DocumentsScreen extends StatefulWidget {
  final String? filterStatus;

  const DocumentsScreen({super.key, this.filterStatus});

  @override
  State<DocumentsScreen> createState() => _DocumentsScreenState();
}

class _DocumentsScreenState extends State<DocumentsScreen> {
  final TextEditingController _searchController = TextEditingController();
  String _selectedStatusFilter = 'All';

  final List<String> _filters = ['All', 'Verified', 'Pending', 'High Risk'];

  @override
  void initState() {
    super.initState();
    if (widget.filterStatus != null) {
      _selectedStatusFilter = widget.filterStatus!;
    }
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _fetchDocuments();
    });
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  void _fetchDocuments() {
    final authProvider = Provider.of<AuthProvider>(context, listen: false);
    final documentProvider = Provider.of<DocumentProvider>(context, listen: false);
    final companyId = authProvider.user?.companyId;
    documentProvider.fetchDocuments(companyId: companyId);
  }

  @override
  Widget build(BuildContext context) {
    final documentProvider = Provider.of<DocumentProvider>(context);

    var docs = documentProvider.documents;

    // Search filter
    if (_searchController.text.trim().isNotEmpty) {
      final query = _searchController.text.trim().toLowerCase();
      docs = docs
          .where((d) =>
              d.filename.toLowerCase().contains(query) ||
              d.originalFilename.toLowerCase().contains(query) ||
              d.id.toString().contains(query))
          .toList();
    }

    // Status filter
    if (_selectedStatusFilter != 'All') {
      if (_selectedStatusFilter == 'High Risk') {
        docs = docs.where((d) => d.riskLevel.toLowerCase() == 'high').toList();
      } else {
        docs = docs
            .where((d) => d.status.toLowerCase() == _selectedStatusFilter.toLowerCase())
            .toList();
      }
    }

    return Scaffold(
      backgroundColor: AppColors.darkBackground,
      appBar: const FinGuardAppBar(
        title: 'Documents',
        showActions: true,
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (_) => const DocumentUploadScreen()),
          );
        },
        backgroundColor: AppColors.cyan,
        child: const Icon(Icons.add_rounded, color: AppColors.darkBackground, size: 28),
      ),
      body: RefreshIndicator(
        onRefresh: () async => _fetchDocuments(),
        color: AppColors.cyan,
        backgroundColor: AppColors.darkSurface,
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Search Input Bar
              Container(
                decoration: BoxDecoration(
                  color: AppColors.darkSurface,
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: AppColors.darkBorder),
                ),
                child: TextField(
                  controller: _searchController,
                  onChanged: (_) => setState(() {}),
                  style: const TextStyle(color: Colors.white, fontSize: 14),
                  decoration: InputDecoration(
                    hintText: 'Search documents by name or ID...',
                    hintStyle: const TextStyle(color: AppColors.textMuted, fontSize: 13),
                    prefixIcon: const Icon(Icons.search_rounded, color: AppColors.textSecondary, size: 20),
                    suffixIcon: _searchController.text.isNotEmpty
                        ? IconButton(
                            icon: const Icon(Icons.clear_rounded, color: AppColors.textMuted, size: 18),
                            onPressed: () {
                              _searchController.clear();
                              setState(() {});
                            },
                          )
                        : null,
                    border: InputBorder.none,
                    enabledBorder: InputBorder.none,
                    focusedBorder: InputBorder.none,
                    contentPadding: const EdgeInsets.symmetric(vertical: 14),
                  ),
                ),
              ),

              const SizedBox(height: 12),

              // Filter Chips Row
              SingleChildScrollView(
                scrollDirection: Axis.horizontal,
                child: Row(
                  children: _filters.map((f) {
                    final isSelected = _selectedStatusFilter == f;
                    return Padding(
                      padding: const EdgeInsets.only(right: 8),
                      child: ChoiceChip(
                        label: Text(f),
                        selected: isSelected,
                        onSelected: (_) {
                          setState(() {
                            _selectedStatusFilter = f;
                          });
                        },
                        selectedColor: AppColors.cyan,
                        backgroundColor: AppColors.darkSurface,
                        showCheckmark: false,
                        labelStyle: TextStyle(
                          color: isSelected ? AppColors.darkBackground : AppColors.textSecondary,
                          fontWeight: isSelected ? FontWeight.bold : FontWeight.w500,
                          fontSize: 12,
                        ),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(10),
                          side: BorderSide(
                            color: isSelected ? AppColors.cyan : AppColors.darkBorder,
                          ),
                        ),
                      ),
                    );
                  }).toList(),
                ),
              ),

              const SizedBox(height: 16),

              // Documents List View
              Expanded(
                child: documentProvider.isLoading
                    ? const Center(
                        child: CircularProgressIndicator(color: AppColors.cyan),
                      )
                    : docs.isEmpty
                        ? _buildEmptyState()
                        : ListView.builder(
                            itemCount: docs.length,
                            itemBuilder: (ctx, idx) {
                              final doc = docs[idx];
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
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              color: AppColors.cyan.withValues(alpha: 0.1),
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.folder_open_rounded,
              size: 48,
              color: AppColors.cyan,
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'No documents found',
            style: TextStyle(
              color: Colors.white,
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),
          const SizedBox(height: 6),
          const Text(
            'Upload a financial document to begin audit verification.',
            textAlign: TextAlign.center,
            style: TextStyle(
              color: AppColors.textSecondary,
              fontSize: 12,
            ),
          ),
          const SizedBox(height: 20),
          ElevatedButton.icon(
            onPressed: () {
              Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => const DocumentUploadScreen()),
              );
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.cyan,
              foregroundColor: AppColors.darkBackground,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
            ),
            icon: const Icon(Icons.cloud_upload_rounded, size: 18),
            label: const Text(
              'Upload Document',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
    );
  }
}
