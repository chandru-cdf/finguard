import logging
from typing import Dict, Any, List
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """
    Feature Engineering Service for FinGuard Fraud Detection.
    Extracts and derives numerical, ratio, and statistical features from
    OCR ExtractedData models and database transaction history.
    """

    FEATURE_NAMES = [
        'transaction_amount',
        'taxable_amount',
        'total_tax',
        'tax_percentage',
        'total_tax_ratio',
        'vendor_invoice_count',
        'duplicate_invoice_count',
        'amount_deviation_vendor_avg',
        'missing_fields_count'
    ]

    @staticmethod
    def extract_features(ocr_dict: Dict[str, Any], history_records: List[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Extracts feature dictionary for a single document given OCR data and historical context.
        """
        history_records = history_records or []

        # 1. Base monetary values
        total_amount = float(ocr_dict.get('total_amount') or 0.0)
        taxable_amount = float(ocr_dict.get('taxable_amount') or 0.0)
        cgst = float(ocr_dict.get('cgst') or 0.0)
        sgst = float(ocr_dict.get('sgst') or 0.0)
        igst = float(ocr_dict.get('igst') or 0.0)
        total_tax = float(ocr_dict.get('total_tax') or (cgst + sgst + igst))

        # 2. Ratios
        tax_percentage = (total_tax / taxable_amount * 100.0) if taxable_amount > 0 else 0.0
        total_tax_ratio = (total_tax / total_amount) if total_amount > 0 else 0.0

        # 3. Vendor Statistics
        vendor_name = (ocr_dict.get('vendor_name') or '').strip().lower()
        invoice_number = (ocr_dict.get('invoice_number') or '').strip().lower()

        vendor_matches = [
            r for r in history_records
            if (r.get('vendor_name') or '').strip().lower() == vendor_name and vendor_name != 'not found'
        ]
        vendor_invoice_count = float(len(vendor_matches))

        # Duplicate count (same vendor + invoice number, excluding current doc id)
        curr_doc_id = ocr_dict.get('document_id')
        duplicate_matches = [
            r for r in history_records
            if (r.get('invoice_number') or '').strip().lower() == invoice_number
            and invoice_number not in ['', 'not found']
            and (r.get('vendor_name') or '').strip().lower() == vendor_name
            and r.get('document_id') != curr_doc_id
        ]
        duplicate_invoice_count = float(len(duplicate_matches))

        # Amount deviation from vendor average
        if vendor_matches:
            vendor_amounts = [float(r.get('total_amount') or 0.0) for r in vendor_matches if r.get('total_amount')]
            vendor_avg = np.mean(vendor_amounts) if vendor_amounts else total_amount
        else:
            vendor_avg = total_amount

        amount_deviation_vendor_avg = abs(total_amount - vendor_avg) / (vendor_avg + 1e-5)

        # 4. Missing fields count
        critical_keys = [
            'invoice_number', 'invoice_date', 'vendor_name', 'customer_name',
            'gst_number', 'pan_number', 'total_amount', 'taxable_amount',
            'billing_address'
        ]
        missing_fields_count = float(sum(
            1 for k in critical_keys
            if not ocr_dict.get(k) or str(ocr_dict.get(k)).lower() in ['not found', 'none', 'null', '']
        ))

        return {
            'transaction_amount': round(total_amount, 2),
            'taxable_amount': round(taxable_amount, 2),
            'total_tax': round(total_tax, 2),
            'tax_percentage': round(tax_percentage, 2),
            'total_tax_ratio': round(total_tax_ratio, 4),
            'vendor_invoice_count': vendor_invoice_count,
            'duplicate_invoice_count': duplicate_invoice_count,
            'amount_deviation_vendor_avg': round(amount_deviation_vendor_avg, 4),
            'missing_fields_count': missing_fields_count
        }

    @staticmethod
    def features_to_dataframe(features_dict: Dict[str, float]) -> pd.DataFrame:
        """Converts feature dictionary into single-row Pandas DataFrame with exact feature order."""
        return pd.DataFrame([features_dict])[FeatureEngineer.FEATURE_NAMES]
