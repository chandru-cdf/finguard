/// Company Model representing organization profile
class CompanyModel {
  final int id;
  final String name;
  final String gstNumber;
  final String email;
  final String phone;
  final String status;
  final String? createdAt;

  CompanyModel({
    required this.id,
    required this.name,
    required this.gstNumber,
    required this.email,
    required this.phone,
    this.status = 'Verified',
    this.createdAt,
  });

  factory CompanyModel.fromJson(Map<String, dynamic> json) {
    return CompanyModel(
      id: json['id'] is int ? json['id'] : int.parse(json['id'].toString()),
      name: json['name'] ?? json['company_name'] ?? '',
      gstNumber: json['gst_number'] ?? json['gstNumber'] ?? '',
      email: json['email'] ?? '',
      phone: json['phone'] ?? json['phone_number'] ?? '',
      status: json['status'] ?? 'Active',
      createdAt: json['created_at']?.toString(),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'gst_number': gstNumber,
      'email': email,
      'phone': phone,
      'status': status,
      'created_at': createdAt,
    };
  }
}
