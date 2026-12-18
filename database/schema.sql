-- ============================================================================
-- FinGuard – Smart Financial Auditing & Compliance System
-- Database Schema Script (Phase 2)
-- Database: MySQL 8.0+
-- Engine: InnoDB | Character Set: utf8mb4
-- ============================================================================

CREATE DATABASE IF NOT EXISTS `finguard_db` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE `finguard_db`;

-- Disable foreign key checks for clean table execution
SET FOREIGN_KEY_CHECKS = 0;

-- Drop tables if they exist
DROP TABLE IF EXISTS `notifications`;
DROP TABLE IF EXISTS `audit_reports`;
DROP TABLE IF EXISTS `blockchain_records`;
DROP TABLE IF EXISTS `document_tampering_results`;
DROP TABLE IF EXISTS `tax_compliance_results`;
DROP TABLE IF EXISTS `fraud_results`;
DROP TABLE IF EXISTS `extracted_data`;
DROP TABLE IF EXISTS `documents`;
DROP TABLE IF EXISTS `users`;
DROP TABLE IF EXISTS `companies`;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================================================
-- 1. COMPANIES TABLE
-- Stores corporate client and enterprise account profiles.
-- ============================================================================
CREATE TABLE `companies` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `company_name` VARCHAR(255) NOT NULL,
    `gst_number` VARCHAR(15) NOT NULL,
    `email` VARCHAR(255) NOT NULL,
    `phone_number` VARCHAR(20) NOT NULL,
    `address` TEXT NULL,
    `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_companies_gst` (`gst_number`),
    UNIQUE KEY `uk_companies_email` (`email`),
    INDEX `idx_companies_name` (`company_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 2. USERS TABLE
-- Manages platform user authentication, roles (Admin, Company, Auditor), and profiles.
-- ============================================================================
CREATE TABLE `users` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `company_id` BIGINT NULL,
    `full_name` VARCHAR(150) NOT NULL,
    `email` VARCHAR(255) NOT NULL,
    `password_hash` VARCHAR(255) NOT NULL,
    `phone_number` VARCHAR(20) NOT NULL,
    `role` ENUM('Admin', 'Company', 'Auditor') NOT NULL DEFAULT 'Company',
    `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_users_email` (`email`),
    INDEX `idx_users_role` (`role`),
    INDEX `idx_users_company_id` (`company_id`),
    CONSTRAINT `fk_users_company` FOREIGN KEY (`company_id`) 
        REFERENCES `companies` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 3. DOCUMENTS TABLE
-- Tracks financial document uploads (Invoices, Receipts) with cryptographic hashes.
-- ============================================================================
CREATE TABLE `documents` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `company_id` BIGINT NOT NULL,
    `uploaded_by_user_id` BIGINT NOT NULL,
    `file_name` VARCHAR(255) NOT NULL,
    `original_filename` VARCHAR(255) NOT NULL,
    `file_path` VARCHAR(500) NOT NULL,
    `file_type` VARCHAR(50) NOT NULL,
    `file_size` BIGINT NOT NULL,
    `sha256_hash` VARCHAR(64) NOT NULL,
    `status` ENUM('Pending', 'Processing', 'Verified', 'Flagged', 'Approved', 'Rejected') NOT NULL DEFAULT 'Pending',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_documents_sha256` (`sha256_hash`),
    INDEX `idx_documents_company` (`company_id`),
    INDEX `idx_documents_user` (`uploaded_by_user_id`),
    INDEX `idx_documents_status` (`status`),
    CONSTRAINT `fk_documents_company` FOREIGN KEY (`company_id`) 
        REFERENCES `companies` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_documents_user` FOREIGN KEY (`uploaded_by_user_id`) 
        REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 4. EXTRACTED_DATA TABLE
-- Holds structured financial data extracted from documents via OCR engine.
-- ============================================================================
CREATE TABLE `extracted_data` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT NOT NULL,
    `invoice_number` VARCHAR(100) NULL,
    `invoice_date` DATE NULL,
    `company_name` VARCHAR(255) NULL,
    `vendor_name` VARCHAR(255) NULL,
    `customer_name` VARCHAR(255) NULL,
    `gst_number` VARCHAR(20) NULL,
    `pan_number` VARCHAR(20) NULL,
    `total_amount` DECIMAL(15,2) NULL,
    `taxable_amount` DECIMAL(15,2) NULL,
    `cgst` DECIMAL(15,2) NULL,
    `sgst` DECIMAL(15,2) NULL,
    `igst` DECIMAL(15,2) NULL,
    `total_tax` DECIMAL(15,2) NULL,
    `billing_address` TEXT NULL,
    `shipping_address` TEXT NULL,
    `raw_text` LONGTEXT NULL,
    `extraction_status` ENUM('Processing', 'Completed', 'Failed', 'Needs Review') NOT NULL DEFAULT 'Processing',
    `confidence_score` DECIMAL(5,2) NULL,
    `quality_label` VARCHAR(50) NULL DEFAULT 'Medium Quality',
    `is_manually_corrected` BOOLEAN NOT NULL DEFAULT FALSE,
    `correction_history` JSON NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_extracted_document_id` (`document_id`),
    INDEX `idx_extracted_vendor` (`vendor_name`),
    INDEX `idx_extracted_invoice_num` (`invoice_number`),
    INDEX `idx_extracted_status` (`extraction_status`),
    CONSTRAINT `fk_extracted_document` FOREIGN KEY (`document_id`) 
        REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 5. FRAUD_RESULTS TABLE
-- Stores Machine Learning anomaly scores, duplicate flags, and risk assessments.
-- ============================================================================
CREATE TABLE `fraud_results` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT NOT NULL,
    `anomaly_score` DECIMAL(5,4) NOT NULL DEFAULT 0.0000,
    `is_duplicate` BOOLEAN NOT NULL DEFAULT FALSE,
    `duplicate_of_document_id` BIGINT NULL,
    `risk_level` ENUM('Low', 'Medium', 'High') NOT NULL DEFAULT 'Low',
    `fraud_reasons` JSON NULL,
    `model_version` VARCHAR(50) NOT NULL DEFAULT 'v1.0',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_fraud_document_id` (`document_id`),
    INDEX `idx_fraud_risk_level` (`risk_level`),
    INDEX `idx_fraud_duplicate_of` (`duplicate_of_document_id`),
    CONSTRAINT `fk_fraud_document` FOREIGN KEY (`document_id`) 
        REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_fraud_duplicate_document` FOREIGN KEY (`duplicate_of_document_id`) 
        REFERENCES `documents` (`id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 6. BLOCKCHAIN_RECORDS TABLE
-- Immutably anchors document hashes to Ethereum/Ganache smart contracts.
-- ============================================================================
CREATE TABLE `blockchain_records` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT NOT NULL,
    `transaction_hash` VARCHAR(66) NOT NULL,
    `block_number` BIGINT NULL,
    `contract_address` VARCHAR(42) NULL,
    `document_hash` VARCHAR(64) NOT NULL,
    `blockchain_timestamp` DATETIME NULL,
    `verification_status` BOOLEAN NOT NULL DEFAULT TRUE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_blockchain_document_id` (`document_id`),
    UNIQUE KEY `uk_blockchain_tx_hash` (`transaction_hash`),
    INDEX `idx_blockchain_doc_hash` (`document_hash`),
    CONSTRAINT `fk_blockchain_document` FOREIGN KEY (`document_id`) 
        REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 7. AUDIT_REPORTS TABLE
-- Manages compliance reviews, auditor notes, and final audit sign-offs.
-- ============================================================================
CREATE TABLE `audit_reports` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT NOT NULL,
    `auditor_id` BIGINT NOT NULL,
    `audit_status` ENUM('Pending', 'Approved', 'Flagged', 'Rejected') NOT NULL DEFAULT 'Pending',
    `auditor_notes` TEXT NULL,
    `compliance_score` DECIMAL(5,2) NULL,
    `report_file_path` VARCHAR(500) NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_audit_document` (`document_id`),
    INDEX `idx_audit_auditor` (`auditor_id`),
    INDEX `idx_audit_status` (`audit_status`),
    CONSTRAINT `fk_audit_document` FOREIGN KEY (`document_id`) 
        REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_audit_auditor` FOREIGN KEY (`auditor_id`) 
        REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 8. NOTIFICATIONS TABLE
-- Stores user alert messages, fraud warning notifications, and system logs.
-- ============================================================================
CREATE TABLE `notifications` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `user_id` BIGINT NOT NULL,
    `title` VARCHAR(255) NOT NULL,
    `message` TEXT NOT NULL,
    `type` ENUM('Alert', 'Info', 'Warning', 'System') NOT NULL DEFAULT 'Info',
    `is_read` BOOLEAN NOT NULL DEFAULT FALSE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    INDEX `idx_notifications_user` (`user_id`),
    INDEX `idx_notifications_read` (`is_read`),
    CONSTRAINT `fk_notifications_user` FOREIGN KEY (`user_id`) 
        REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 9. TAX_COMPLIANCE_RESULTS TABLE (Phase 7)
-- Stores GST validation status, tax calculation checks, and overall tax compliance status.
-- ============================================================================
CREATE TABLE `tax_compliance_results` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT NOT NULL,
    `gst_number` VARCHAR(20) NULL,
    `gst_status` ENUM('Valid Format', 'Invalid Format', 'Missing GST', 'Needs Verification') NOT NULL DEFAULT 'Missing GST',
    `taxable_amount` DECIMAL(15,2) NULL,
    `cgst` DECIMAL(15,2) NULL,
    `sgst` DECIMAL(15,2) NULL,
    `igst` DECIMAL(15,2) NULL,
    `total_tax` DECIMAL(15,2) NULL,
    `invoice_total` DECIMAL(15,2) NULL,
    `tax_calculation_status` ENUM('Correct', 'Incorrect', 'Missing Amounts') NOT NULL DEFAULT 'Missing Amounts',
    `compliance_status` ENUM('COMPLIANT', 'NON-COMPLIANT', 'NEEDS REVIEW') NOT NULL DEFAULT 'NEEDS REVIEW',
    `compliance_reason` TEXT NULL,
    `validated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_tax_compliance_doc_id` (`document_id`),
    INDEX `idx_tax_compliance_status` (`compliance_status`),
    INDEX `idx_gst_status` (`gst_status`),
    CONSTRAINT `fk_tax_compliance_document` FOREIGN KEY (`document_id`) 
        REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 10. DOCUMENT_TAMPERING_RESULTS TABLE (Phase 8)
-- Stores document image forensics analysis, tampering scores, and forgery indicators.
-- ============================================================================
CREATE TABLE `document_tampering_results` (
    `id` BIGINT NOT NULL AUTO_INCREMENT,
    `document_id` BIGINT NOT NULL,
    `tampering_score` INT NOT NULL DEFAULT 0,
    `tampering_status` ENUM('Low Suspicion', 'Suspicious', 'High Suspicion', 'Needs Manual Review') NOT NULL DEFAULT 'Low Suspicion',
    `detected_indicators` JSON NULL,
    `analysis_summary` TEXT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_tampering_doc_id` (`document_id`),
    INDEX `idx_tampering_status` (`tampering_status`),
    INDEX `idx_tampering_score` (`tampering_score`),
    CONSTRAINT `fk_tampering_document` FOREIGN KEY (`document_id`) 
        REFERENCES `documents` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

