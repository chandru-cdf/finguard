# FinGuard – Smart Financial Auditing & Compliance System (Phase 3 Flutter Frontend)

This is the official Flutter frontend application for **FinGuard**, designed with Material 3, Provider state management, and integrated with the Flask JWT Authentication & Backend API services.

---

## 📁 Part 1 – Flutter Project Structure & Directory Purpose

```
frontend/lib/
│
├── main.dart                   # Application entry point with MultiProvider setup & Theme switching
├── config/                     # System configuration files
│   └── api_config.dart         # Backend base URLs (Android/Web/Desktop), endpoints & timeout settings
├── models/                     # Data Models with JSON Serialization
│   ├── user_model.dart         # Authenticated User data structure & role getters
│   ├── company_model.dart      # Organization profile model
│   ├── notification_model.dart # Audit alert notification model
│   └── dashboard_stats_model.dart # Counter stats for Admin, Company, Auditor dashboards
├── services/                   # Service Layer
│   ├── storage_service.dart    # SharedPreferences wrapper for persistent JWT & user session
│   └── api_service.dart        # Reusable HTTP client (GET, POST, PUT, DELETE) with auth header injection
├── providers/                  # State Management (Provider)
│   ├── auth_provider.dart      # Authentication state (Login, Register, Logout, Token validation)
│   ├── theme_provider.dart     # Light/Dark mode state management
│   └── dashboard_provider.dart # Dashboard metrics & notification list state
├── screens/                    # Application UI Screens
│   ├── splash/                 # Splash branding screen with auto token check
│   ├── login/                  # User login screen with JWT authentication API call
│   ├── register/               # User registration screen with role selection & GST validation
│   ├── forgot_password/        # Password reset request screen
│   ├── dashboard/              # Role-Based Dashboards
│   │   ├── main_dashboard_screen.dart # Dashboard Shell hosting drawer & bottom navigation
│   │   ├── admin_dashboard.dart       # Admin KPIs (Users, Companies, Docs, Fraud, Audits)
│   │   ├── company_dashboard.dart     # Company Portal (Upload view, Verification status)
│   │   └── auditor_dashboard.dart     # Auditor Queue (Pending reviews, Fraud alerts)
│   ├── profile/                # User Profile detail overview screen
│   ├── notifications/          # Filterable System & Audit notification screen
│   └── settings/               # App configuration & dark mode settings screen
├── widgets/                    # Reusable Custom UI Components
│   ├── custom_button.dart      # Modern button with built-in loading indicator
│   ├── custom_textfield.dart   # Form input with icons and password toggle visibility
│   ├── loading_indicator.dart  # Custom animated loading spinner
│   ├── error_view.dart         # Network connection error view with retry action
│   ├── empty_state_view.dart   # Clean empty state data display widget
│   ├── stat_card.dart          # Counter card widget for role metrics
│   ├── app_drawer.dart         # Navigation Drawer menu with user profile header
│   └── app_bottom_navbar.dart  # Shell Bottom Navigation Bar
├── utils/                      # Helper & Utility Classes
│   ├── validators.dart         # Form validation rules (Email, Password, Phone, GSTIN)
│   └── constants.dart          # Storage keys, app strings, available user roles
└── theme/                      # Material 3 Design System
    ├── colors.dart             # Enterprise Color Palette (#1E3A8A, #2563EB, #F8FAFC, etc.)
    └── app_theme.dart          # Light and Dark ThemeData definitions with Google Fonts
```

---

## 🎨 Part 2 – UI Theme Palette

| UI Token | Color Hex | Description |
| :--- | :--- | :--- |
| **Primary** | `#1E3A8A` | Deep Navy Blue |
| **Secondary** | `#2563EB` | Royal Blue Accent |
| **Background** | `#F8FAFC` | Slate Light Canvas |
| **Success** | `#10B981` | Emerald Green |
| **Warning** | `#F59E0B` | Amber Alert |
| **Error** | `#EF4444` | Coral Red Error |

---

## 🔑 Part 4 – Authentication & API Integration Flow

1. **POST `/api/v1/auth/login`**:
   - Request Body: `{"email": "user@domain.com", "password": "Password123"}`
   - Response: Returns `access_token` and `user` profile dictionary.
2. **Token Persistence**:
   - Saved automatically in `SharedPreferences` under key `finguard_jwt_token`.
3. **POST `/api/v1/auth/register`**:
   - Request Body: `{"full_name": "...", "email": "...", "password": "...", "phone_number": "...", "role": "Admin|Company|Auditor"}`
4. **Token Expiry**:
   - If server returns HTTP `401 Unauthorized`, `ApiService` automatically clears stored token and notifies `AuthProvider` to redirect user to `LoginScreen`.

---

## 🧪 Part 11 – Testing & Emulator Integration Guide

### 1. Backend IP Configurations
- **Android Emulator**: `http://10.0.2.2:5000/api/v1`
- **Windows / Web / iOS**: `http://127.0.0.1:5000/api/v1`

### 2. Launch Commands
```bash
# Get dependencies
flutter pub get

# Run on Web / Windows / Connected Device
flutter run

# Run on specific target
flutter run -d chrome
flutter run -d windows
```

### 3. Sample API Responses

#### Login Response Example (`POST /api/v1/auth/login`)
```json
{
  "status": "success",
  "message": "Login successful.",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": 1,
      "full_name": "System Administrator",
      "email": "admin@finguard.com",
      "phone_number": "9876543210",
      "role": "Admin",
      "company_id": null,
      "is_active": true,
      "created_at": "2026-07-30T05:00:00"
    }
  }
}
```

#### Register Response Example (`POST /api/v1/auth/register`)
```json
{
  "status": "success",
  "message": "User registered successfully.",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": 2,
      "full_name": "Acme Admin",
      "email": "acme@company.com",
      "phone_number": "9876543211",
      "role": "Company",
      "company_id": 1,
      "is_active": true
    }
  }
}
```

---

## 🚀 Key Highlights & Exclusions
- ✅ Material 3 Theme with Light/Dark Mode toggle.
- ✅ Provider State Management (`AuthProvider`, `ThemeProvider`, `DashboardProvider`).
- ✅ Reusable HTTP Service Layer with timeout & error handling.
- ✅ Form Validation (Email, Password strength, Indian Phone, GSTIN regex).
- 🚫 **Excluded Scope**: OCR, Machine Learning, Blockchain Storage, and Document Upload execution were intentionally excluded per Phase 3 scope directives.
