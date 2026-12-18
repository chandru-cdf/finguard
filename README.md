<<<<<<< HEAD
# FinGuard – Intelligent Financial Auditing & Insurance Claim Verification System

[![Build Status](https://img.shields.io/badge/Build-Passing-brightgreen)]()
[![Version](https://img.shields.io/badge/Version-1.0.0--Release-blue)]()
[![License](https://img.shields.io/badge/License-Proprietary-red)]()

**FinGuard** is an enterprise-grade, AI-driven, blockchain-backed financial auditing and insurance claim verification system. Built using a decoupled architecture with a cross-platform **Flutter** mobile client and a **Python Flask RESTful API** backend, FinGuard automates invoice processing, Tesseract OCR data extraction, ML-driven fraud detection (Isolation Forest & Duplicate Detection), SHA-256 cryptographic hashing, Ethereum blockchain tamper-proofing (Solidity/Ganache/Web3.py), push notifications (Firebase Cloud Messaging), dynamic PDF audit report generation (ReportLab), and real-time executive/auditor analytics dashboards.

---

## Technical Stack

| Layer | Technology |
| :--- | :--- |
| **Mobile Client** | Flutter 3.x / Dart (Native Android & iOS) |
| **Backend REST API** | Python 3.12, Flask, Flask-RESTful, Flask-JWT-Extended |
| **WSGI Server** | Gunicorn (5 worker processes, timeout=120s) |
| **Reverse Proxy** | Nginx with SSL/TLS Termination & HTTP/2 |
| **Database** | MySQL 8.0 with SQLAlchemy ORM & PyMySQL |
| **Optical Character Recognition** | Tesseract OCR 5.x, OpenCV, Pillow, PyTesseract |
| **Machine Learning** | Scikit-learn (Isolation Forest), Pandas, NumPy, Joblib |
| **Blockchain Storage** | Solidity (`DocumentRegistry.sol`), Ganache, Web3.py, Ethereum RPC |
| **Push Notifications** | Firebase Cloud Messaging (FCM), `firebase-admin` SDK |
| **Report Generation** | ReportLab PDF engine |
| **Security & Auth** | JWT Authentication, Bcrypt Password Hashing, CORS, SHA-256 Hashing |

---

## 1. System Architecture

```
                                  +-----------------------+
                                  | Flutter Mobile Client |
                                  | (Android APK / iOS)   |
                                  +-----------+-----------+
                                              |
                                              | HTTPS / REST API
                                              v
                                  +-----------+-----------+
                                  | Nginx Reverse Proxy   |
                                  | Port 80 / 443 (SSL)   |
                                  +-----------+-----------+
                                              |
                                              | Proxy Pass
                                              v
                                  +-----------+-----------+
                                  | Gunicorn WSGI Server  |
                                  | 127.0.0.1:5000        |
                                  +-----------+-----------+
                                              |
                               +--------------+--------------+
                               |                             |
                               v                             v
                   +-----------+-----------+     +-----------+-----------+
                   | Flask API Server      |     | MySQL 8.0 Database    |
                   | (Blueprints & Auth)   | <-> | (Users, Invoices,     |
                   +-----------+-----------+     | Audit Logs, Risks)    |
                               |                 +-----------------------+
       +-----------------------+-----------------------+
       |                       |                       |
       v                       v                       v
+------+------+         +------+------+         +------+------+
| Tesseract   |         | Isolation   |         | Ethereum /  |
| OCR Engine  |         | Forest ML   |         | Ganache RPC |
+-------------+         +-------------+         +-------------+
```

---

## 2. Directory Structure

```
FinGuard/
├── backend/                           # Flask Backend Application Root
│   ├── app.py                         # Flask Development Application Launcher
│   ├── wsgi.py                        # Gunicorn Production Entry Point
│   ├── gunicorn.conf.py               # Production Gunicorn Server Configuration
│   ├── config.py                      # Centralized Configuration & Environment Specs
│   ├── requirements.txt               # Backend Python Dependencies
│   ├── .env.example                   # Template Environment Variables for Production
│   ├── app/                           # Core Flask Application Package
│   │   ├── __init__.py                # App Factory & Extension Initialization
│   │   ├── models/                    # SQLAlchemy Relational Models
│   │   │   ├── user.py                # User & Role Schemas
│   │   │   ├── document.py            # Financial Document & OCR Schemas
│   │   │   ├── risk_assessment.py     # Fraud & Risk Assessment Schemas
│   │   │   ├── blockchain_record.py   # Immutable Blockchain Ledger Schema
│   │   │   ├── notification.py        # Reminder & FCM Alert Schemas
│   │   │   └── audit_report.py        # Audit Report Schemas
│   │   ├── routes/                    # Flask REST API Blueprints
│   │   │   ├── main.py                # System Health (GET /api/v1/health)
│   │   │   ├── auth.py                # User Auth & JWT Token Routing
│   │   │   ├── documents.py           # Document Upload & Retrieval
│   │   │   ├── ocr.py                 # Tesseract OCR Data Extraction
│   │   │   ├── ml.py                  # Anomaly & Duplicate ML Scoring
│   │   │   ├── blockchain.py          # Ethereum Hash Anchoring & Verification
│   │   │   ├── notifications.py       # Notification Management & Push Dispatch
│   │   │   ├── reports.py             # PDF Audit Report Exporting
│   │   │   └── analytics.py           # Executive & Auditor Dashboards
│   │   ├── services/                  # Business & Integration Logic
│   │   │   ├── ocr_service.py         # PyTesseract Integration & Image Processing
│   │   │   ├── ml_service.py          # Isolation Forest Model Pipeline
│   │   │   ├── blockchain_service.py  # Web3.py & Ganache Provider
│   │   │   ├── fcm_service.py         # Firebase Cloud Messaging Delivery
│   │   │   └── report_service.py      # ReportLab PDF Construction Engine
│   │   └── uploads/                   # Secure Physical Storage for Uploaded Documents
│   ├── nginx/                         # Nginx Reverse Proxy Server Config
│   │   └── finguard.conf              # Nginx SSL & Proxy Configuration
│   └── tests/                         # Automated Unit & Integration Test Suite (46 Tests)
├── frontend/                          # Flutter Mobile Client Application Root
│   ├── lib/                           # Dart Source Code
│   │   ├── main.dart                  # Flutter App Entry Point
│   │   ├── models/                    # Data DTOs and JSON Serialization
│   │   ├── providers/                 # State Management (Provider / ChangeNotifier)
│   │   ├── services/                  # HTTP REST API Client & Firebase Integration
│   │   └── screens/                   # User Interface Screens (Role-based Dashboards)
│   ├── android/                       # Native Android Project & Gradle Build Config
│   └── ios/                           # Native iOS Xcode Project Config
├── database/                          # DDL Scripts & Database Migrations
└── README.md                          # Comprehensive System Documentation
```

---

## 3. Environment Setup & Installation Guide

### Prerequisites
- **Python**: Version `3.12.x`
- **MySQL Server**: Version `8.0+`
- **Flutter SDK**: Version `3.19.x` or higher
- **Tesseract OCR**: Installed on host system (`/usr/bin/tesseract` or `C:\Program Files\Tesseract-OCR\tesseract.exe`)
- **Node.js / Ganache**: Ganache CLI or Ganache Desktop GUI for Ethereum testnet

---

### Step-by-Step Backend Setup

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create isolated virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate

# 4. Install production dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 5. Copy configuration template & edit variables
cp .env.example .env
```

---

## 4. Production Environment Configuration (`.env`)

Configure `backend/.env` with production-grade values:

```ini
# Flask Security Settings
FLASK_ENV=production
SECRET_KEY=prod_super_secret_key_change_in_production_2026
JWT_SECRET_KEY=prod_jwt_secret_token_key_2026_change_in_production

# MySQL Relational Database
DATABASE_URL=mysql+pymysql://finguard_user:SecurePassword123!@localhost:3306/finguard_db

# Machine Learning & Tesseract OCR Path
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe

# Ethereum Blockchain / Ganache Node
BLOCKCHAIN_RPC_URL=http://127.0.0.1:7545
SMART_CONTRACT_ADDRESS=0x1234567890abcdef1234567890abcdef12345678
BLOCKCHAIN_PRIVATE_KEY=0x4f3a...

# Firebase Push Notifications (Optional FCM)
FIREBASE_CREDENTIALS_PATH=app/services/firebase_credentials.json

# Gunicorn WSGI Configuration
GUNICORN_WORKERS=5
GUNICORN_TIMEOUT=120
```

---

## 5. Machine Learning & OCR Pipeline Setup

1. **Tesseract OCR**: Ensure Tesseract binaries are installed and PATH points to `tesseract.exe`.
2. **Isolation Forest Model**: FinGuard's anomaly detection pipeline evaluates transaction values, risk flags, and tax compliance indices. To initialize or retrain the model:
   ```bash
   cd backend
   python -c "from app.services.ml_service import MLService; MLService.train_model()"
   ```

---

## 6. Blockchain Smart Contract Setup (Ethereum / Ganache)

1. Launch Ganache on `http://127.0.0.1:7545`.
2. Deploy the `DocumentRegistry.sol` smart contract located in `backend/app/blockchain/contracts/`:
   ```bash
   cd backend
   python -c "from app.services.blockchain_service import BlockchainService; BlockchainService.deploy_contract()"
   ```
3. Update `SMART_CONTRACT_ADDRESS` in `.env` with the deployed contract address.

---

## 7. WSGI & Nginx Production Deployment Guide

### Running WSGI Server via Gunicorn

```bash
cd backend
gunicorn --config gunicorn.conf.py wsgi:app
```

### Nginx Reverse Proxy Configuration (`backend/nginx/finguard.conf`)

Place the Nginx configuration in `/etc/nginx/sites-available/finguard` and symlink to `/etc/nginx/sites-enabled/`:

```nginx
server {
    listen 80;
    server_name api.finguard.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.finguard.com;

    ssl_certificate /etc/letsencrypt/live/api.finguard.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.finguard.com/privkey.pem;

    client_max_body_size 16M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 8. Mobile Application Build Instructions

### Android Build Process

```bash
cd frontend

# Fetch Flutter dependencies
flutter pub get

# Build Release APK (Independent Binary)
flutter build apk --release

# Output Location:
# build/app/outputs/flutter-apk/app-release.apk

# Build Android App Bundle (Google Play Store Distribution)
flutter build appbundle --release

# Output Location:
# build/app/outputs/bundle/release/app-release.aab
```

### iOS Deployment Process (macOS Host Required)

1. Open `frontend/ios/Runner.xcworkspace` in Xcode.
2. In **Signing & Capabilities**, select your Apple Developer Team and specify Bundle ID `com.finguard.audit`.
3. Run Product > Archive.
4. Export the `.ipa` package for App Store or Ad-Hoc distribution.

---

## 9. Comprehensive API Reference

| Endpoint | Method | Role Required | Description |
| :--- | :--- | :--- | :--- |
| `GET /api/v1/health` | GET | Public | Dynamic system health & DB check (`SELECT 1`) |
| `POST /api/v1/auth/login` | POST | Public | User authentication returning JWT bearer token |
| `POST /api/v1/auth/register` | POST | Public / Admin | Register new Auditor / Financial Manager |
| `POST /api/v1/documents/upload` | POST | Authenticated | Upload financial document for OCR processing |
| `GET /api/v1/documents` | GET | Authenticated | Fetch paginated list of uploaded invoices |
| `POST /api/v1/ocr/extract` | POST | Authenticated | Trigger Tesseract OCR processing on uploaded document |
| `POST /api/v1/ml/assess-risk` | POST | Authenticated | Compute anomaly score using Isolation Forest |
| `POST /api/v1/blockchain/verify` | POST | Authenticated | Compute SHA-256 hash & verify against Ganache ledger |
| `GET /api/v1/reports/generate/:id`| GET | Auditor / Admin | Download ReportLab PDF audit compliance report |
| `GET /api/v1/analytics/auditor` | GET | Auditor / Admin | Fetch auditor dashboard metrics & priority queue |
| `GET /api/v1/analytics/compliance`| GET | Admin | Fetch compliance breakdown & historical risk trends |

---

## 10. Automated Testing & Verification Suite

Execute the full backend test suite to verify database integrity, authentication, OCR processing, ML predictions, blockchain verification, and analytics endpoints:

```bash
cd backend
python -m unittest discover -s tests -p "test_*.py"
```

**Test Execution Summary**:
- **Total Test Suites**: 11 Test Modules
- **Total Executed Tests**: 46 Tests
- **Status**: **100% PASSING** (`OK`)

---

## 11. Maintenance & Database Backup Guidelines

### Database Backup Script
```bash
mysqldump -u finguard_user -p finguard_db > finguard_db_backup_$(date +%Y%m%d).sql
```

### Database Restoration Script
```bash
mysql -u finguard_user -p finguard_db < finguard_db_backup_20260912.sql
```

---

**PROJECT STATUS**: **READY FOR FINAL DEMONSTRATION**
=======
# FinGuard – Financial Fraud Detection & Compliance System

FinGuard is a full-stack financial security and compliance platform combining OCR document extraction, machine learning anomaly/fraud detection, document tampering & blockchain integrity checks, tax/GST validation, audit reporting, and a Flutter client application.

## Project Structure
- `backend/` — API routes, controllers, services, database setup (`database/`), ML/OCR/forensics/tax/blockchain modules, and tests
- `frontend/` — Flutter mobile/desktop application (`lib/` screens, models, providers, services, and widgets)
- `database/` — SQL schema and seed scripts (`schema.sql`, `seed.sql`)
- `documentation/` — API documentation (`api_docs.md`) and Postman collection

## Core Capabilities
- **OCR & Document Processing:** Extracts structured fields from financial documents (`ocr/`, `forensics/`)
- **Fraud & Anomaly Detection:** ML-based transaction/document risk analysis (`ml/`, including Isolation Forest training and detection)
- **Integrity & Blockchain Verification:** Tampering detection and smart contract integrity tracking (`DocumentIntegrity.sol`, `blockchain_service.py`, `tampering_service.py`)
- **Tax & Compliance:** GST validation, tax calculations, and compliance checks (`tax/`)
- **Reporting & Analytics:** Audit report generation and analytics dashboards (`reports/`, `analytics_service.py`)
- **Client App:** Multi-screen Flutter UI for dashboards, document upload, fraud alerts, tax compliance, integrity verification, and reports (`frontend/lib/`)

## Getting Started

### 1. Backend Setup
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
>>>>>>> origin/main
