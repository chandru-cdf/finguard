import '../models/compliance_model.dart';
import 'api_service.dart';

/// Network Data Source Service for Phase 8 Compliance Schedules APIs
class ComplianceApiService {
  /// Fetch all compliance schedules
  static Future<List<ComplianceScheduleModel>> getSchedules({String? status, String? type}) async {
    final Map<String, String> queryParams = {};
    if (status != null) queryParams['status'] = status;
    if (type != null) queryParams['submission_type'] = type;

    final response = await ApiService.get('/compliance/schedules', queryParams: queryParams);
    if (response is Map<String, dynamic> && response['data'] != null) {
      final list = response['data'] as List;
      return list.map((item) => ComplianceScheduleModel.fromJson(item)).toList();
    }
    return [];
  }

  /// Fetch upcoming compliance schedules
  static Future<List<ComplianceScheduleModel>> getUpcomingSchedules() async {
    final response = await ApiService.get('/compliance/schedules/upcoming');
    if (response is Map<String, dynamic> && response['data'] != null) {
      final list = response['data'] as List;
      return list.map((item) => ComplianceScheduleModel.fromJson(item)).toList();
    }
    return [];
  }

  /// Fetch overdue compliance schedules
  static Future<List<ComplianceScheduleModel>> getOverdueSchedules() async {
    final response = await ApiService.get('/compliance/schedules/overdue');
    if (response is Map<String, dynamic> && response['data'] != null) {
      final list = response['data'] as List;
      return list.map((item) => ComplianceScheduleModel.fromJson(item)).toList();
    }
    return [];
  }

  /// Fetch single compliance schedule details
  static Future<ComplianceScheduleModel> getScheduleById(int scheduleId) async {
    final response = await ApiService.get('/compliance/schedules/$scheduleId');
    if (response is Map<String, dynamic> && response['data'] != null) {
      return ComplianceScheduleModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Compliance schedule #$scheduleId not found', statusCode: 404);
  }

  /// Submit document for compliance schedule
  static Future<ComplianceScheduleModel> submitDocumentForSchedule(int scheduleId, int documentId) async {
    final response = await ApiService.post(
      '/compliance/schedules/$scheduleId/submit',
      body: {'document_id': documentId},
    );
    if (response is Map<String, dynamic> && response['data'] != null) {
      return ComplianceScheduleModel.fromJson(response['data']);
    }
    throw ApiException(message: 'Failed to submit document for compliance schedule', statusCode: 500);
  }

  /// Trigger manual reminder check
  static Future<void> triggerReminderCheck() async {
    await ApiService.post('/compliance/check-reminders');
  }
}
