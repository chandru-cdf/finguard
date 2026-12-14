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
