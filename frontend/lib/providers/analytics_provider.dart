import 'package:flutter/material.dart';
import '../models/analytics_model.dart';
import '../services/analytics_api_service.dart';

/// State Management Provider for FinGuard Analytics & Dashboards (Phase 10)
class AnalyticsProvider extends ChangeNotifier {
  bool _isLoading = false;
  String? _errorMessage;
  String _selectedDateRange = 'all'; // '7d', '30d', '3m', '6m', 'all'

  DashboardSummaryModel? _companySummary;
  RiskDistributionModel? _riskDistribution;
  AnomalySummaryModel? _anomalySummary;

  AuditorDashboardSummaryModel? _auditorSummary;
  List<PriorityDocumentModel> _priorityDocuments = [];

  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;
  String get selectedDateRange => _selectedDateRange;

  DashboardSummaryModel? get companySummary => _companySummary;
  RiskDistributionModel? get riskDistribution => _riskDistribution;
  AnomalySummaryModel? get anomalySummary => _anomalySummary;

  AuditorDashboardSummaryModel? get auditorSummary => _auditorSummary;
  List<PriorityDocumentModel> get priorityDocuments => _priorityDocuments;

  void setDateRange(String dateRange) {
    if (_selectedDateRange != dateRange) {
      _selectedDateRange = dateRange;
      notifyListeners();
    }
  }

  /// Fetch full Company Dashboard payload
  Future<void> fetchCompanyDashboard({String? dateRange}) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final range = dateRange ?? _selectedDateRange;
      final data = await AnalyticsApiService.fetchCompanyDashboard(dateRange: range);
      _companySummary = data['summary'];
      _riskDistribution = data['risk_distribution'];
      _anomalySummary = data['anomalies'];
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _errorMessage = e.toString();
      _isLoading = false;
      notifyListeners();
    }
  }

  /// Fetch full Auditor Dashboard payload
  Future<void> fetchAuditorDashboard({String? dateRange}) async {
    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final range = dateRange ?? _selectedDateRange;
      final data = await AnalyticsApiService.fetchAuditorDashboard(dateRange: range);
      _auditorSummary = data['summary'];
      _priorityDocuments = data['priority_documents'];
      _isLoading = false;
      notifyListeners();
    } catch (e) {
      _errorMessage = e.toString();
      _isLoading = false;
      notifyListeners();
    }
  }
}
