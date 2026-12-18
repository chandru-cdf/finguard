-- ============================================================================
-- FinGuard – Smart Financial Auditing & Compliance System
-- Database Seed Script (Phase 2)
-- Sample Seed Data for Database Testing & Verification
-- ============================================================================

USE `finguard_db`;

-- Set timezone to UTC
SET time_zone = "+00:00";

-- Disable FK constraints during seed insertion
SET FOREIGN_KEY_CHECKS = 0;

-- Clear existing data
TRUNCATE TABLE `notifications`;
TRUNCATE TABLE `audit_reports`;
TRUNCATE TABLE `blockchain_records`;
TRUNCATE TABLE `fraud_results`;
TRUNCATE TABLE `extracted_data`;
TRUNCATE TABLE `documents`;
TRUNCATE TABLE `users`;
TRUNCATE TABLE `companies`;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 1. SEED COMPANIES
-- ============================================================================
INSERT INTO `companies` (`id`, `company_name`, `gst_number`, `email`, `phone_number`, `address`, `is_active`, `created_at`, `updated_at`) VALUES
(1, 'FinGuard Enterprise Corp', '22AAAAA0000A1Z5', 'contact@finguard.org', '+91 9876543210', '100 Tech Park, Silicon Valley, Bengaluru, KA 560100', TRUE, NOW(), NOW()),
(2, 'Apex Global Logistics Pvt Ltd', '33BBBCA1111B1Z9', 'finance@apexglobal.com', '+91 9812345678', '45 Logistics Hub, Port Road, Chennai, TN 600001', TRUE, NOW(), NOW());

-- ============================================================================
-- 2. SEED USERS
-- Passwords: All hashed passwords below represent plain text 'Password123!' (bcrypt hashed)
-- ============================================================================
INSERT INTO `users` (`id`, `company_id`, `full_name`, `email`, `password_hash`, `phone_number`, `role`, `is_active`, `created_at`, `updated_at`) VALUES
(1, 1, 'System Administrator', 'admin@finguard.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', '+91 9999988888', 'Admin', TRUE, NOW(), NOW()),
(2, 1, 'Sarah Jenkins (Finance Manager)', 'sarah@finguard.org', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', '+91 9876543210', 'Company', TRUE, NOW(), NOW()),
(3, 2, 'David Miller (Auditor)', 'david.auditor@compliance.org', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', '+91 9777766666', 'Auditor', TRUE, NOW(), NOW());

-- ============================================================================
-- 3. SEED DOCUMENTS
-- ============================================================================
INSERT INTO `documents` (`id`, `company_id`, `uploaded_by_user_id`, `file_name`, `original_filename`, `file_path`, `file_type`, `file_size`, `sha256_hash`, `status`, `created_at`, `updated_at`) VALUES
(1, 1, 2, 'inv_2026_001.pdf', 'Vendor_Invoice_001.pdf', 'uploads/inv_2026_001.pdf', 'application/pdf', 1048576, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 'Verified', NOW(), NOW()),
(2, 1, 2, 'inv_2026_002.pdf', 'Vendor_Invoice_002.pdf', 'uploads/inv_2026_002.pdf', 'application/pdf', 2097152, '8f434346648f6b96df89dda901c5176b10a6d83961dd3c1ac88b59b2dc327aa4', 'Flagged', NOW(), NOW());

-- ============================================================================
-- 4. SEED EXTRACTED DATA
-- ============================================================================
INSERT INTO `extracted_data` (`id`, `document_id`, `invoice_number`, `invoice_date`, `vendor_name`, `total_amount`, `tax_amount`, `line_items`, `raw_text`, `confidence_score`, `created_at`, `updated_at`) VALUES
(1, 1, 'INV-2026-901', '2026-07-15', 'Acme Server Infrastructure', 45000.00, 8100.00, '[{"item": "Cloud Server Hosting", "qty": 1, "price": 45000.00}]', 'INVOICE INV-2026-901 Acme Server Infrastructure Total: 45000 Tax: 8100', 98.50, NOW(), NOW()),
(2, 2, 'INV-2026-902', '2026-07-18', 'Alpha Tech Supplies', 125000.00, 22500.00, '[{"item": "Workstations", "qty": 5, "price": 25000.00}]', 'INVOICE INV-2026-902 Alpha Tech Supplies Total: 125000 Tax: 22500', 92.10, NOW(), NOW());

-- ============================================================================
-- 5. SEED FRAUD RESULTS
-- ============================================================================
INSERT INTO `fraud_results` (`id`, `document_id`, `anomaly_score`, `is_duplicate`, `duplicate_of_document_id`, `risk_level`, `fraud_reasons`, `model_version`, `created_at`, `updated_at`) VALUES
(1, 1, 0.0250, FALSE, NULL, 'Low', '[]', 'v1.0', NOW(), NOW()),
(2, 2, 0.7850, TRUE, 1, 'High', '["Duplicate Invoice Number Detected", "Unusual Tax Calculation Variance"]', 'v1.0', NOW(), NOW());

-- ============================================================================
-- 6. SEED BLOCKCHAIN RECORDS
-- ============================================================================
INSERT INTO `blockchain_records` (`id`, `document_id`, `transaction_hash`, `block_number`, `contract_address`, `document_hash`, `blockchain_timestamp`, `verification_status`, `created_at`, `updated_at`) VALUES
(1, 1, '0x88df014782928373ef8402928374920481029384729103948201938471029384', 10425, '0x5FbDB2315678afecb367f032d93F642f64180aa3', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', NOW(), TRUE, NOW(), NOW());

-- ============================================================================
-- 7. SEED AUDIT REPORTS
-- ============================================================================
INSERT INTO `audit_reports` (`id`, `document_id`, `auditor_id`, `audit_status`, `auditor_notes`, `compliance_score`, `report_file_path`, `created_at`, `updated_at`) VALUES
(1, 1, 3, 'Approved', 'Verified tax invoice matched against GST portal record.', 99.00, 'reports/audit_doc_1.pdf', NOW(), NOW());

-- ============================================================================
-- 8. SEED NOTIFICATIONS
-- ============================================================================
INSERT INTO `notifications` (`id`, `user_id`, `title`, `message`, `type`, `is_read`, `created_at`, `updated_at`) VALUES
(1, 2, 'Document Verified', 'Document inv_2026_001.pdf has been verified and anchored on blockchain.', 'Info', TRUE, NOW(), NOW()),
(2, 3, 'Fraud Risk Alert', 'High risk anomaly detected in Document inv_2026_002.pdf. Review required.', 'Warning', FALSE, NOW(), NOW());
