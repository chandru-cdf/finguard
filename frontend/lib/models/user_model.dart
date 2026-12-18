import 'dart:convert';

/// User Model representing authenticated FinGuard user profile
class UserModel {
  final int id;
  final String fullName;
  final String email;
  final String phoneNumber;
  final String role; // Admin, Company, Auditor
  final int? companyId;
  final String? companyName;
  final String? gstNumber;
  final bool isActive;
  final String? createdAt;

  UserModel({
    required this.id,
    required this.fullName,
    required this.email,
    required this.phoneNumber,
    required this.role,
    this.companyId,
    this.companyName,
    this.gstNumber,
    this.isActive = true,
    this.createdAt,
  });

  /// Factory constructor to create UserModel from JSON Map
  factory UserModel.fromJson(Map<String, dynamic> json) {
    return UserModel(
      id: json['id'] is int ? json['id'] : int.parse(json['id'].toString()),
      fullName: json['full_name'] ?? json['fullName'] ?? '',
      email: json['email'] ?? '',
      phoneNumber: json['phone_number'] ?? json['phoneNumber'] ?? '',
      role: json['role'] ?? 'Company',
      companyId: json['company_id'] != null
          ? (json['company_id'] is int
              ? json['company_id']
              : int.tryParse(json['company_id'].toString()))
          : null,
      companyName: json['company_name'] as String?,
      gstNumber: json['gst_number'] as String?,
      isActive: json['is_active'] ?? true,
      createdAt: json['created_at']?.toString(),
    );
  }


  /// Convert UserModel to JSON Map
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'full_name': fullName,
      'email': email,
      'phone_number': phoneNumber,
      'role': role,
      'company_id': companyId,
      'is_active': isActive,
      'created_at': createdAt,
    };
  }

  /// Convert to JSON string for local storage
  String toRawJson() => json.encode(toJson());

  /// Create UserModel from raw JSON string
  factory UserModel.fromRawJson(String str) =>
      UserModel.fromJson(json.decode(str));

  bool get isAdmin => role == 'Admin';
  bool get isCompany => role == 'Company';
  bool get isAuditor => role == 'Auditor';
}
