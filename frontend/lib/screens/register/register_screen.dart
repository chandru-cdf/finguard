import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/auth_provider.dart';
import '../../theme/colors.dart';
import '../../widgets/cyber_security_background.dart';
import '../main_mobile_shell.dart';

/// Clean Multi-Step Mobile Registration Screen
class RegisterScreen extends StatefulWidget {
  const RegisterScreen({super.key});

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  int _currentStep = 0;
  final _formKey = GlobalKey<FormState>();

  final TextEditingController _nameController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _phoneController = TextEditingController();
  final TextEditingController _companyController = TextEditingController();
  final TextEditingController _gstController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();
  final TextEditingController _confirmPasswordController = TextEditingController();

  String _selectedRole = 'Company';
  bool _obscurePassword = true;

  @override
  void dispose() {
    _nameController.dispose();
    _emailController.dispose();
    _phoneController.dispose();
    _companyController.dispose();
    _gstController.dispose();
    _passwordController.dispose();
    _confirmPasswordController.dispose();
    super.dispose();
  }

  Future<void> _handleRegister() async {
    if (!_formKey.currentState!.validate()) return;
    if (_passwordController.text != _confirmPasswordController.text) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Passwords do not match'), backgroundColor: AppColors.error),
      );
      return;
    }

    final authProvider = Provider.of<AuthProvider>(context, listen: false);

    final success = await authProvider.register(
      fullName: _nameController.text.trim(),
      email: _emailController.text.trim(),
      password: _passwordController.text.trim(),
      phoneNumber: _phoneController.text.trim(),
      companyName: _companyController.text.trim(),
      gstNumber: _gstController.text.trim(),
      role: _selectedRole,
    );

    if (!mounted) return;

    if (success) {
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (_) => const MainMobileShell()),
      );
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(authProvider.errorMessage ?? 'Registration failed'), backgroundColor: AppColors.error),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      backgroundColor: const Color(0xFF040814),
      appBar: AppBar(title: const Text('Create Account'), backgroundColor: Colors.transparent, elevation: 0),
      body: CyberSecurityBackground(
        child: SafeArea(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: Form(
              key: _formKey,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Step Indicator Bar
                  Row(
                    children: [
                    _buildStepIndicator(1, 'Personal', _currentStep >= 0),
                    Expanded(child: Divider(color: _currentStep >= 1 ? AppColors.primary : AppColors.border, thickness: 2)),
                    _buildStepIndicator(2, 'Company', _currentStep >= 1),
                    Expanded(child: Divider(color: _currentStep >= 2 ? AppColors.primary : AppColors.border, thickness: 2)),
                    _buildStepIndicator(3, 'Security', _currentStep >= 2),
                  ],
                ),
                const SizedBox(height: 28),

                // Step Content
                if (_currentStep == 0) _buildStep1(isDark),
                if (_currentStep == 1) _buildStep2(isDark),
                if (_currentStep == 2) _buildStep3(isDark),

                const SizedBox(height: 32),

                // Step Buttons Row
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    if (_currentStep > 0)
                      OutlinedButton(
                        onPressed: () => setState(() => _currentStep--),
                        child: const Text('Back'),
                      )
                    else
                      const SizedBox.shrink(),

                    if (_currentStep < 2)
                      ElevatedButton(
                        onPressed: () {
                          if (_validateCurrentStep()) {
                            setState(() => _currentStep++);
                          }
                        },
                        child: const Text('Next Step'),
                      )
                    else
                      ElevatedButton(
                        onPressed: authProvider.isLoading ? null : _handleRegister,
                        style: ElevatedButton.styleFrom(backgroundColor: AppColors.success),
                        child: authProvider.isLoading
                            ? const SizedBox(width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                            : const Text('Submit & Register'),
                      ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    ),
    );
  }

  bool _validateCurrentStep() {
    if (_currentStep == 0) {
      return _nameController.text.trim().isNotEmpty && _emailController.text.contains('@') && _phoneController.text.trim().isNotEmpty;
    } else if (_currentStep == 1) {
      return _companyController.text.trim().isNotEmpty && _gstController.text.trim().isNotEmpty;
    }
    return true;
  }

  Widget _buildStepIndicator(int stepNum, String title, bool isActive) {
    return Column(
      children: [
        CircleAvatar(
          radius: 14,
          backgroundColor: isActive ? AppColors.primary : Colors.grey.shade300,
          child: Text('$stepNum', style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold, color: isActive ? Colors.white : Colors.grey.shade700)),
        ),
        const SizedBox(height: 4),
        Text(title, style: TextStyle(fontSize: 10, fontWeight: FontWeight.bold, color: isActive ? AppColors.primary : AppColors.textMuted)),
      ],
    );
  }

  Widget _buildStep1(bool isDark) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Step 1: Personal Details', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        const SizedBox(height: 16),
        TextFormField(
          controller: _nameController,
          validator: (v) => v == null || v.trim().isEmpty ? 'Enter full name' : null,
          decoration: const InputDecoration(labelText: 'Full Name', prefixIcon: Icon(Icons.person_outline_rounded)),
        ),
        const SizedBox(height: 14),
        TextFormField(
          controller: _emailController,
          keyboardType: TextInputType.emailAddress,
          validator: (v) => v == null || !v.contains('@') ? 'Enter valid email' : null,
          decoration: const InputDecoration(labelText: 'Email Address', prefixIcon: Icon(Icons.email_outlined)),
        ),
        const SizedBox(height: 14),
        TextFormField(
          controller: _phoneController,
          keyboardType: TextInputType.phone,
          validator: (v) => v == null || v.trim().isEmpty ? 'Enter phone number' : null,
          decoration: const InputDecoration(labelText: 'Phone Number', prefixIcon: Icon(Icons.phone_outlined)),
        ),
      ],
    );
  }

  Widget _buildStep2(bool isDark) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Step 2: Corporate Details', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        const SizedBox(height: 16),
        TextFormField(
          controller: _companyController,
          validator: (v) => v == null || v.trim().isEmpty ? 'Enter company name' : null,
          decoration: const InputDecoration(labelText: 'Company Name', prefixIcon: Icon(Icons.business_rounded)),
        ),
        const SizedBox(height: 14),
        TextFormField(
          controller: _gstController,
          validator: (v) => v == null || v.trim().isEmpty ? 'Enter GST number' : null,
          decoration: const InputDecoration(labelText: 'GST Number (GSTIN)', prefixIcon: Icon(Icons.badge_outlined)),
        ),
        const SizedBox(height: 14),
        DropdownButtonFormField<String>(
          value: _selectedRole,
          items: const [
            DropdownMenuItem(value: 'Company', child: Text('Company Account')),
            DropdownMenuItem(value: 'Auditor', child: Text('Auditor Account')),
          ],
          onChanged: (val) {
            if (val != null) setState(() => _selectedRole = val);
          },
          decoration: const InputDecoration(labelText: 'Account Role', prefixIcon: Icon(Icons.admin_panel_settings_outlined)),
        ),
      ],
    );
  }

  Widget _buildStep3(bool isDark) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Step 3: Security Credentials', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        const SizedBox(height: 16),
        TextFormField(
          controller: _passwordController,
          obscureText: _obscurePassword,
          validator: (v) => v == null || v.length < 6 ? 'Password must be >= 6 chars' : null,
          decoration: InputDecoration(
            labelText: 'Password',
            prefixIcon: const Icon(Icons.lock_outline_rounded),
            suffixIcon: IconButton(
              icon: Icon(_obscurePassword ? Icons.visibility_off_outlined : Icons.visibility_outlined),
              onPressed: () => setState(() => _obscurePassword = !_obscurePassword),
            ),
          ),
        ),
        const SizedBox(height: 14),
        TextFormField(
          controller: _confirmPasswordController,
          obscureText: _obscurePassword,
          validator: (v) => v == null || v.isEmpty ? 'Confirm password' : null,
          decoration: const InputDecoration(labelText: 'Confirm Password', prefixIcon: Icon(Icons.lock_reset_rounded)),
        ),
      ],
    );
  }
}
