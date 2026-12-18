/// Enterprise Form Field Validators
class AppValidators {
  /// Validates non-empty general text
  static String? validateRequired(String? value, String fieldName) {
    if (value == null || value.trim().isEmpty) {
      return '$fieldName is required.';
    }
    return null;
  }

  /// Validates Email address standard pattern
  static String? validateEmail(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Email address is required.';
    }
    final emailRegExp = RegExp(
      r'^[a-zA-Z0-9.\_%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
    );
    if (!emailRegExp.hasMatch(value.trim())) {
      return 'Please enter a valid email address (e.g. user@domain.com).';
    }
    return null;
  }

  /// Validates Password strength (min 8 chars, 1 uppercase, 1 lowercase, 1 digit)
  static String? validatePassword(String? value) {
    if (value == null || value.isEmpty) {
      return 'Password is required.';
    }
    if (value.length < 8) {
      return 'Password must be at least 8 characters long.';
    }
    if (!RegExp(r'[A-Z]').hasMatch(value)) {
      return 'Password must contain at least one uppercase letter.';
    }
    if (!RegExp(r'[a-z]').hasMatch(value)) {
      return 'Password must contain at least one lowercase letter.';
    }
    if (!RegExp(r'[0-9]').hasMatch(value)) {
      return 'Password must contain at least one number.';
    }
    return null;
  }

  /// Validates Indian 10-digit phone number
  static String? validatePhone(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Phone number is required.';
    }
    final phoneRegExp = RegExp(r'^[6-9]\d{9}$');
    if (!phoneRegExp.hasMatch(value.trim())) {
      return 'Enter a valid 10-digit phone number starting with 6-9.';
    }
    return null;
  }

  /// Validates GSTIN Number (15 alphanumeric standard format)
  static String? validateGST(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'GST Number is required.';
    }
    final gstRegExp = RegExp(
      r'^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$',
    );
    if (!gstRegExp.hasMatch(value.trim().toUpperCase())) {
      return 'Enter a valid 15-character GSTIN (e.g. 22AAAAA0000A1Z5).';
    }
    return null;
  }

  /// Validates Company Name
  static String? validateCompanyName(String? value) {
    if (value == null || value.trim().isEmpty) {
      return 'Company Name is required.';
    }
    if (value.trim().length < 2) {
      return 'Company Name must be at least 2 characters.';
    }
    return null;
  }
}
