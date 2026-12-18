/// Stats models for Role-based Dashboard counters
library;

class AdminDashboardStats {
  final int totalUsers;
  final int totalCompanies;
  final int totalDocuments;
  final int fraudCases;
  final int auditReports;

  AdminDashboardStats({
    this.totalUsers = 128,
    this.totalCompanies = 42,
    this.totalDocuments = 1540,
    this.fraudCases = 7,
    this.auditReports = 89,
  });

  factory AdminDashboardStats.fromJson(Map<String, dynamic> json) {
    return AdminDashboardStats(
      totalUsers: json['total_users'] ?? 128,
      totalCompanies: json['total_companies'] ?? 42,
      totalDocuments: json['total_documents'] ?? 1540,
      fraudCases: json['fraud_cases'] ?? 7,
      auditReports: json['audit_reports'] ?? 89,
    );
  }
}

class CompanyDashboardStats {
  final int totalUploadedFiles;
  final int pendingVerifications;
  final int verifiedFiles;
  final int unreadNotifications;
  final int auditReportsGenerated;

  CompanyDashboardStats({
    this.totalUploadedFiles = 34,
    this.pendingVerifications = 3,
    this.verifiedFiles = 31,
    this.unreadNotifications = 5,
    this.auditReportsGenerated = 12,
  });

  factory CompanyDashboardStats.fromJson(Map<String, dynamic> json) {
    return CompanyDashboardStats(
      totalUploadedFiles: json['uploaded_files'] ?? 34,
      pendingVerifications: json['pending_verifications'] ?? 3,
      verifiedFiles: json['verified_files'] ?? 31,
      unreadNotifications: json['unread_notifications'] ?? 5,
      auditReportsGenerated: json['audit_reports'] ?? 12,
    );
  }
}

class AuditorDashboardStats {
  final int pendingReviews;
  final int verifiedDocuments;
  final int fraudAlerts;
  final int totalReportsGenerated;

  AuditorDashboardStats({
    this.pendingReviews = 14,
    this.verifiedDocuments = 450,
    this.fraudAlerts = 5,
    this.totalReportsGenerated = 64,
  });

  factory AuditorDashboardStats.fromJson(Map<String, dynamic> json) {
    return AuditorDashboardStats(
      pendingReviews: json['pending_reviews'] ?? 14,
      verifiedDocuments: json['verified_documents'] ?? 450,
      fraudAlerts: json['fraud_alerts'] ?? 5,
      totalReportsGenerated: json['reports_generated'] ?? 64,
    );
  }
}
