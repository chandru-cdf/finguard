import 'package:flutter/material.dart';
import '../models/document_model.dart';
import '../services/document_api_service.dart';
import '../services/api_service.dart';

/// Provider managing state for FinGuard Document Management Module
class DocumentProvider extends ChangeNotifier {
  List<DocumentModel> _documents = [];
  bool _isLoading = false;
  bool _isUploading = false;
  double _uploadProgress = 0.0;
  String? _errorMessage;

  String _selectedCategory = 'All';
  String _selectedStatus = 'All';
  String _searchQuery = '';

  // Getters
  List<DocumentModel> get documents => _documents;
  bool get isLoading => _isLoading;
  bool get isUploading => _isUploading;
  double get uploadProgress => _uploadProgress;
  String? get errorMessage => _errorMessage;
  String get selectedCategory => _selectedCategory;
  String get selectedStatus => _selectedStatus;
  String get searchQuery => _searchQuery;

  // Document Categories
  static const List<String> categories = [
    'All',
    'Invoice',
    'GST Bills',
    'Financial Statements',
    'Insurance Claim Documents',
  ];

  // Document Status options
  static const List<String> statuses = [
    'All',
    'Pending',
    'Processing',
    'Verified',
    'Flagged',
    'Approved',
    'Rejected',
  ];

  /// Filtered documents list based on client-side search & category
  List<DocumentModel> get filteredDocuments {
    return _documents.where((doc) {
      // Category check
      if (_selectedCategory != 'All' && doc.documentCategory != _selectedCategory) {
        return false;
      }
      // Status check
      if (_selectedStatus != 'All' && doc.status != _selectedStatus) {
        return false;
      }
      // Search query check
      if (_searchQuery.trim().isNotEmpty) {
        final query = _searchQuery.toLowerCase().trim();
        final matchTitle = doc.title.toLowerCase().contains(query);
        final matchName = doc.originalFilename.toLowerCase().contains(query);
        final matchDesc = doc.description.toLowerCase().contains(query);
        final matchCategory = doc.documentCategory.toLowerCase().contains(query);
        final matchHash = doc.sha256Hash.toLowerCase().contains(query);
        return matchTitle || matchName || matchDesc || matchCategory || matchHash;
      }
      return true;
    }).toList();
  }

  /// Fetch documents from backend
  Future<void> fetchDocuments({int? companyId}) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      _documents = await DocumentApiService.fetchDocuments(
        category: _selectedCategory,
        status: _selectedStatus,
        search: _searchQuery,
        companyId: companyId,
      );
    } on ApiException catch (e) {
      _errorMessage = e.message;
    } catch (e) {
      _errorMessage = 'Failed to load documents: ${e.toString()}';
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Set category filter and refresh
  void setCategoryFilter(String category) {
    if (_selectedCategory != category) {
      _selectedCategory = category;
      notifyListeners();
      fetchDocuments();
    }
  }

  /// Set status filter and refresh
  void setStatusFilter(String status) {
    if (_selectedStatus != status) {
      _selectedStatus = status;
      notifyListeners();
      fetchDocuments();
    }
  }

  /// Update search query string
  void setSearchQuery(String query) {
    _searchQuery = query;
    notifyListeners();
  }

  /// Upload new document with progress tracking
  Future<bool> uploadDocument({
    required List<int> fileBytes,
    required String filename,
    required String category,
    String? title,
    String? description,
    int? companyId,
  }) async {
    _isUploading = true;
    _uploadProgress = 0.05;
    _errorMessage = null;
    notifyListeners();

    try {
      final newDoc = await DocumentApiService.uploadDocument(
        fileBytes: fileBytes,
        filename: filename,
        category: category,
        title: title,
        description: description,
        companyId: companyId,
        onProgress: (progress) {
          _uploadProgress = progress;
          notifyListeners();
        },
      );

      _uploadProgress = 1.0;
      _documents.insert(0, newDoc);
      notifyListeners();
      return true;
    } on ApiException catch (e) {
      _errorMessage = e.message;
      return false;
    } catch (e) {
      _errorMessage = 'Upload error: ${e.toString()}';
      return false;
    } finally {
      _isUploading = false;
      notifyListeners();
    }
  }

  /// Delete document by ID
  Future<bool> deleteDocument(int docId) async {
    _errorMessage = null;
    try {
      final success = await DocumentApiService.deleteDocument(docId);
      if (success) {
        _documents.removeWhere((doc) => doc.id == docId);
        notifyListeners();
        return true;
      }
      return false;
    } on ApiException catch (e) {
      _errorMessage = e.message;
      return false;
    } catch (e) {
      _errorMessage = 'Failed to delete document: ${e.toString()}';
      return false;
    }
  }

  /// Clear any error messages
  void clearError() {
    _errorMessage = null;
    notifyListeners();
  }
}
