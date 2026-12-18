import os
import joblib
import logging
from typing import Dict, Any, List, Tuple
import numpy as np
import pandas as pd

from app.ml.feature_engineering import FeatureEngineer
from app.ml.preprocessing import MLPreprocessor

logger = logging.getLogger(__name__)

class FraudDetector:
    """
    Core Machine Learning & Rule-Based Fraud & Anomaly Detection Engine for FinGuard.
    Combines:
    1. Isolation Forest Unsupervised Anomaly Detection
    2. Rule-Based Duplicate Invoice Detection
    3. Rule-Based Financial & Tax Consistency Validation
    4. Composite Risk Scoring Engine (0-100)
    """

    MODEL_VERSION = 'v1.0-IsolationForest'

    def __init__(self, model_path: str = None, scaler_path: str = None):
        base_dir = os.path.dirname(__file__)
        self.model_path = model_path or os.path.join(base_dir, 'model', 'isolation_forest_v1.joblib')
        self.scaler_path = scaler_path or os.path.join(base_dir, 'model', 'scaler_v1.joblib')

        self.preprocessor = MLPreprocessor(scaler_path=self.scaler_path)
        self.model = None
        self._load_model_and_scaler()

    def _load_model_and_scaler(self):
        """Loads trained IsolationForest model and scaler artifacts from disk."""
        if os.path.exists(self.model_path):
            try:
                self.model = joblib.load(self.model_path)
                logger.info(f"Isolation Forest model loaded successfully from {self.model_path}")
            except Exception as e:
                logger.error(f"Failed to load Isolation Forest model artifact: {e}")
                self.model = None

        self.preprocessor.load_scaler()

    def analyze_document_fraud(
        self,
        ocr_data: Dict[str, Any],
        history_records: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Executes end-to-end fraud analysis pipeline for a document:
        Feature Extraction -> Scaling -> Isolation Forest Prediction ->
        Rule Checks (Duplicate & Tax Inconsistency) -> Composite Risk Score (0-100) -> Reason Generation.
        """
        history_records = history_records or []
        reasons: List[str] = []

        # 1. Feature Engineering
        features = FeatureEngineer.extract_features(ocr_data, history_records)
        df_feat = FeatureEngineer.features_to_dataframe(features)

        # 2. ML Isolation Forest Anomaly Detection
        raw_score, norm_anomaly_score = self._compute_ml_anomaly_score(df_feat)

        if norm_anomaly_score >= 0.60:
            reasons.append("Unusual financial pattern detected by Isolation Forest ML model.")

        # 3. Rule-Based Duplicate Detection
        is_duplicate, dup_doc_id, dup_reason = self.check_duplicate_invoice(ocr_data, history_records)
        if is_duplicate and dup_reason:
            reasons.append(dup_reason)

        # 4. Rule-Based Tax & Financial Consistency Checks
        tax_mismatch, tax_reason = self.check_tax_consistency(ocr_data)
        if tax_mismatch and tax_reason:
            reasons.append(tax_reason)

        # 5. Outlier & Missing Field Checks
        if features['amount_deviation_vendor_avg'] > 2.5 and features['vendor_invoice_count'] > 1:
            reasons.append(
                f"Transaction amount exceeds vendor's historical average by {int(features['amount_deviation_vendor_avg'] * 100)}%."
            )

        if features['missing_fields_count'] >= 3:
            reasons.append(f"High number of missing critical financial fields ({int(features['missing_fields_count'])} fields missing).")

        # 6. Composite Risk Score Engine (0-100)
        risk_score = self.calculate_composite_risk_score(
            norm_anomaly_score=norm_anomaly_score,
            is_duplicate=is_duplicate,
            tax_mismatch=tax_mismatch,
            missing_fields_count=int(features['missing_fields_count']),
            amount_dev=features['amount_deviation_vendor_avg']
        )

        # 7. Determine Risk Level & Fraud Status
        if risk_score >= 71.0:
            risk_level = 'High'
            fraud_status = 'High Risk'
        elif risk_score >= 31.0:
            risk_level = 'Medium'
            fraud_status = 'Suspicious'
        else:
            risk_level = 'Low'
            fraud_status = 'Normal'

        if not reasons:
            reasons.append("Standard invoice financial pattern verified.")

        return {
            "document_id": ocr_data.get('document_id'),
            "anomaly_score": round(norm_anomaly_score, 4),
            "raw_decision_score": round(raw_score, 4),
            "risk_score": round(risk_score, 2),
            "risk_level": risk_level,
            "fraud_status": fraud_status,
            "duplicate_flag": is_duplicate,
            "duplicate_of_document_id": dup_doc_id,
            "tax_mismatch_flag": tax_mismatch,
            "anomaly_reasons": reasons,
            "model_version": self.MODEL_VERSION,
            "features": features
        }

    def _compute_ml_anomaly_score(self, df_feat: pd.DataFrame) -> Tuple[float, float]:
        """Runs Isolation Forest model and converts decision score into 0.0 - 1.0 normalized anomaly score."""
        if self.model is None:
            # Fallback heuristic calculation if model file missing
            logger.warning("Isolation Forest model not loaded; using rule heuristic fallback.")
            return 0.0, 0.10

        try:
            X_scaled = self.preprocessor.transform(df_feat)
            decision_score = float(self.model.decision_function(X_scaled)[0])

            # In scikit-learn IsolationForest: decision_function returns negative values for anomalies (e.g. -0.35)
            # and positive for inliers (e.g. +0.15).
            # Convert to normalized 0.0 to 1.0 where 1.0 = highly anomalous.
            norm_anomaly_score = float(np.clip(0.5 - (decision_score * 2.0), 0.0, 1.0))
            return decision_score, norm_anomaly_score
        except Exception as e:
            logger.error(f"Error evaluating Isolation Forest: {e}")
            return 0.0, 0.15

    @staticmethod
    def check_duplicate_invoice(
        ocr_data: Dict[str, Any],
        history_records: List[Dict[str, Any]]
    ) -> Tuple[bool, int, str]:
        """
        Rule-Based Duplicate Detection Layer:
        Checks if invoice number + vendor, or invoice number + total amount match an existing document.
        """
        inv_num = (ocr_data.get('invoice_number') or '').strip().upper()
        vendor = (ocr_data.get('vendor_name') or '').strip().upper()
        total_amt = ocr_data.get('total_amount')
        curr_doc_id = ocr_data.get('document_id')

        if not inv_num or inv_num in ['NOT FOUND', 'NONE', 'NULL', '']:
            return False, None, ""

        for rec in history_records:
            if rec.get('document_id') == curr_doc_id:
                continue

            rec_inv = (rec.get('invoice_number') or '').strip().upper()
            rec_vendor = (rec.get('vendor_name') or '').strip().upper()
            rec_amt = rec.get('total_amount')

            if rec_inv == inv_num and rec_inv not in ['NOT FOUND', '']:
                # Same invoice number + same vendor
                if rec_vendor == vendor and vendor not in ['NOT FOUND', '']:
                    return True, rec.get('document_id'), f"Duplicate invoice number '{inv_num}' previously submitted for vendor '{ocr_data.get('vendor_name')}' (Document #{rec.get('document_id')})."

                # Same invoice number + same total amount
                if total_amt is not None and rec_amt is not None and abs(float(total_amt) - float(rec_amt)) < 0.01:
                    return True, rec.get('document_id'), f"Duplicate invoice reference '{inv_num}' with matching total amount (Rs. {total_amt}) found (Document #{rec.get('document_id')})."

        return False, None, ""

    @staticmethod
    def check_tax_consistency(ocr_data: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Rule-Based Financial Consistency Checks:
        1. Taxable Amount + Total Tax ≈ Total Amount
        2. CGST + SGST + IGST ≈ Total Tax
        """
        total_amount = ocr_data.get('total_amount')
        taxable_amount = ocr_data.get('taxable_amount')
        cgst = ocr_data.get('cgst')
        sgst = ocr_data.get('sgst')
        igst = ocr_data.get('igst')
        total_tax = ocr_data.get('total_tax')

        # Check 1: Total Tax components match sum of CGST, SGST, IGST
        if total_tax is not None:
            sum_components = (float(cgst or 0.0) + float(sgst or 0.0) + float(igst or 0.0))
            if sum_components > 0 and abs(float(total_tax) - sum_components) > 1.0:
                return True, f"Tax component mismatch: CGST + SGST + IGST (Rs. {sum_components:.2f}) does not match Total Tax (Rs. {float(total_tax):.2f})."

        # Check 2: Taxable Amount + Total Tax match Total Amount
        if total_amount is not None and taxable_amount is not None and total_tax is not None:
            calc_total = float(taxable_amount) + float(total_tax)
            if abs(float(total_amount) - calc_total) > 2.0:
                return True, f"Total amount inconsistency: Taxable Amount (Rs. {float(taxable_amount):.2f}) + Total Tax (Rs. {float(total_tax):.2f}) = Rs. {calc_total:.2f}, but Grand Total is Rs. {float(total_amount):.2f}."

        return False, ""

    @staticmethod
    def calculate_composite_risk_score(
        norm_anomaly_score: float,
        is_duplicate: bool,
        tax_mismatch: bool,
        missing_fields_count: int,
        amount_dev: float
    ) -> float:
        """
        Calculates composite risk score from 0 to 100 based on weighted risk indicators:
        - ML Anomaly Score: 0 to 50 pts
        - Duplicate Invoice Flag: +30 pts
        - Tax Inconsistency Flag: +15 pts
        - Missing Critical Fields: +10 pts
        - Amount Deviation: +15 pts
        """
        score = norm_anomaly_score * 50.0

        if is_duplicate:
            score += 30.0

        if tax_mismatch:
            score += 15.0

        if missing_fields_count >= 3:
            score += 10.0

        if amount_dev > 2.5:
            score += 15.0

        return float(np.clip(score, 0.0, 100.0))
