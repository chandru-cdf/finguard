import re
import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class FinancialFieldExtractor:
    """
    Modular Regular Expression & Pattern Matching Extraction Engine
    for structured financial data metadata fields from OCR raw text.
    """

    @staticmethod
    def extract_fields(raw_text: str) -> Dict[str, Any]:
        """
        Executes modular regular expression and keyword extraction rules.
        Returns dictionary containing all 15 structured financial fields.
        """
        if not raw_text or not raw_text.strip():
            return FinancialFieldExtractor._empty_fields_dict()

        text = raw_text.strip()
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        # 1. Invoice Number
        invoice_number = FinancialFieldExtractor._extract_invoice_number(text, lines)

        # 2. Invoice Date
        invoice_date = FinancialFieldExtractor._extract_invoice_date(text)

        # 3. GST Number (GSTIN: 15 alphanumeric characters)
        gst_number = FinancialFieldExtractor._extract_gst_number(text)

        # 4. PAN Number (PAN: 10 alphanumeric characters)
        pan_number = FinancialFieldExtractor._extract_pan_number(text)

        # 5. Amounts: Total Amount, Taxable Amount, CGST, SGST, IGST, Total Tax
        amounts = FinancialFieldExtractor._extract_amounts(text)

        # 6. Entity Names: Vendor Name, Customer Name, Company Name
        parties = FinancialFieldExtractor._extract_parties(lines, text)

        # 7. Addresses: Billing Address & Shipping Address
        addresses = FinancialFieldExtractor._extract_addresses(text)

        return {
            "invoice_number": invoice_number,
            "invoice_date": invoice_date,
            "company_name": parties.get("company_name"),
            "vendor_name": parties.get("vendor_name"),
            "customer_name": parties.get("customer_name"),
            "gst_number": gst_number,
            "pan_number": pan_number,
            "total_amount": amounts.get("total_amount"),
            "taxable_amount": amounts.get("taxable_amount"),
            "cgst": amounts.get("cgst"),
            "sgst": amounts.get("sgst"),
            "igst": amounts.get("igst"),
            "total_tax": amounts.get("total_tax"),
            "billing_address": addresses.get("billing_address"),
            "shipping_address": addresses.get("shipping_address"),
        }

    @staticmethod
    def _empty_fields_dict() -> Dict[str, Any]:
        """Returns default dictionary with None values for all 15 financial fields."""
        return {
            "invoice_number": None,
            "invoice_date": None,
            "company_name": None,
            "vendor_name": None,
            "customer_name": None,
            "gst_number": None,
            "pan_number": None,
            "total_amount": None,
            "taxable_amount": None,
            "cgst": None,
            "sgst": None,
            "igst": None,
            "total_tax": None,
            "billing_address": None,
            "shipping_address": None,
        }

    @staticmethod
    def _extract_invoice_number(text: str, lines: list) -> Optional[str]:
        """Extracts Invoice Number using common document patterns."""
        patterns = [
            r'(?:Invoice|Inv|Bill|Ref|Voucher)\s*(?:No|Num|Number|#|\.)[\s:]*([A-Z0-9\-\/]{3,30})',
            r'(?:INV|BILL)[\s\-\:\#]+([A-Z0-9\-\/]{3,30})',
            r'Invoice\s*:\s*([A-Z0-9\-\/]{3,30})',
            r'Bill\s*No\.?\s*:?\s*([A-Z0-9\-\/]{3,30})'
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                inv_num = match.group(1).strip()
                if len(inv_num) >= 3 and not inv_num.lower().startswith(('date', 'total', 'gst')):
                    return inv_num

        # Check line-by-line fallback
        for line in lines[:10]:
            if 'invoice' in line.lower() or 'bill' in line.lower():
                parts = re.split(r'[:\s]+', line)
                for part in parts:
                    clean_part = re.sub(r'[^A-Z0-9\-\/]', '', part.upper())
                    if len(clean_part) >= 4 and any(c.isdigit() for c in clean_part):
                        return clean_part
        return None

    @staticmethod
    def _extract_invoice_date(text: str) -> Optional[str]:
        """Extracts invoice date and formats as YYYY-MM-DD string."""
        date_patterns = [
            r'(?:Invoice\s*Date|Dated|Date)[\s:]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
            r'(?:Invoice\s*Date|Dated|Date)[\s:]*(\d{1,2}\s+[A-Za-z]{3,9}\s+\d{2,4})',
            r'(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})',
            r'(\d{4}[\/\-\.]\d{1,2}[\/\-\.]\d{1,2})',
            r'(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})'
        ]

        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for raw_date_str in matches:
                parsed = FinancialFieldExtractor._parse_date_str(raw_date_str)
                if parsed:
                    return parsed
        return None

    @staticmethod
    def _parse_date_str(date_str: str) -> Optional[str]:
        """Helper to convert date strings into ISO format YYYY-MM-DD."""
        clean_str = re.sub(r'[^\w\/\-\.]', ' ', date_str).strip()
        formats = [
            '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y',
            '%Y-%m-%d', '%Y/%m/%d',
            '%d/%m/%y', '%d-%m-%y',
            '%d %b %Y', '%d %B %Y',
            '%b %d, %Y', '%B %d, %Y'
        ]
        for fmt in formats:
            try:
                dt = datetime.strptime(clean_str, fmt)
                if 2000 <= dt.year <= 2035:
                    return dt.strftime('%Y-%m-%d')
            except ValueError:
                continue
        return None

    @staticmethod
    def _extract_gst_number(text: str) -> Optional[str]:
        """Extracts 15-character Indian GSTIN (e.g. 22ABCDE1234F1Z5)."""
        gst_pattern = r'\b([0-3][0-9][A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1})\b'
        match = re.search(gst_pattern, text.upper())
        if match:
            return match.group(1)

        # Fallback broader GST pattern matcher
        fallback_pattern = r'GSTIN[\s:]*([0-9A-Z]{15})'
        match_fb = re.search(fallback_pattern, text.upper())
        if match_fb:
            return match_fb.group(1)
        return None

    @staticmethod
    def _extract_pan_number(text: str) -> Optional[str]:
        """Extracts 10-character Indian PAN number (e.g. ABCDE1234F)."""
        pan_pattern = r'\b([A-Z]{5}[0-9]{4}[A-Z]{1})\b'
        matches = re.findall(pan_pattern, text.upper())
        for pan in matches:
            # Check if this PAN is part of a 15-char GSTIN
            if pan in (FinancialFieldExtractor._extract_gst_number(text) or ''):
                return pan
            # If not part of GSTIN, return first independent PAN
            return pan

        # Check for explicit PAN label
        explicit_match = re.search(r'PAN[\s:]*([A-Z]{5}[0-9]{4}[A-Z]{1})', text.upper())
        if explicit_match:
            return explicit_match.group(1)

        return None

    @staticmethod
    def _extract_amounts(text: str) -> Dict[str, Optional[float]]:
        """Extracts numerical monetary values for total amount, taxable amount, CGST, SGST, IGST, total tax."""
        result = {
            "total_amount": None,
            "taxable_amount": None,
            "cgst": None,
            "sgst": None,
            "igst": None,
            "total_tax": None
        }

        # Regex patterns for amounts
        patterns = {
            "total_amount": [
                r'(?:Grand\s*Total|Total\s*Amount|Net\s*Payable|Amount\s*Payable)[\s:]*(?:₹|Rs\.?|INR)?[\s]*([\d,]+\.\d{2}|[\d,]+)',
                r'₹\s*([\d,]+\.\d{2})'
            ],
            "taxable_amount": [
                r'(?:Taxable\s*Value|Taxable\s*Amount|Sub\s*Total|Subtotal)[\s:]*(?:₹|Rs\.?|INR)?[\s]*([\d,]+\.\d{2}|[\d,]+)'
            ],
            "cgst": [
                r'CGST(?:\s*@\s*[\d\.]+\%|[\s:]+)*(?:₹|Rs\.?|INR)?[\s]*([\d,]+\.\d{2}|[\d,]+)'
            ],
            "sgst": [
                r'SGST(?:\s*@\s*[\d\.]+\%|[\s:]+)*(?:₹|Rs\.?|INR)?[\s]*([\d,]+\.\d{2}|[\d,]+)'
            ],
            "igst": [
                r'IGST(?:\s*@\s*[\d\.]+\%|[\s:]+)*(?:₹|Rs\.?|INR)?[\s]*([\d,]+\.\d{2}|[\d,]+)'
            ],
            "total_tax": [
                r'(?:Total\s*Tax|Tax\s*Amount)[\s:]*(?:₹|Rs\.?|INR)?[\s]*([\d,]+\.\d{2}|[\d,]+)'
            ]
        }

        for key, p_list in patterns.items():
            for p in p_list:
                match = re.search(p, text, re.IGNORECASE)
                if match:
                    val = FinancialFieldExtractor._clean_amount(match.group(1))
                    if val is not None and val > 0:
                        result[key] = val
                        break

        # Calculate missing total_tax if CGST and SGST/IGST exist
        if result["total_tax"] is None:
            calc_tax = 0.0
            if result["cgst"] is not None:
                calc_tax += result["cgst"]
            if result["sgst"] is not None:
                calc_tax += result["sgst"]
            if result["igst"] is not None:
                calc_tax += result["igst"]
            if calc_tax > 0:
                result["total_tax"] = round(calc_tax, 2)

        return result

    @staticmethod
    def _clean_amount(val_str: str) -> Optional[float]:
        """Cleans currency string and converts to float."""
        try:
            clean = re.sub(r'[^\d\.]', '', val_str.replace(',', ''))
            val = float(clean)
            return round(val, 2)
        except Exception:
            return None

    @staticmethod
    def _extract_parties(lines: list, text: str) -> Dict[str, Optional[str]]:
        """Extracts vendor name, customer name, and target company name."""
        vendor_name = None
        customer_name = None
        company_name = None

        # Vendor Name: Top 5 lines usually contain Supplier / Vendor Header
        for line in lines[:5]:
            if not any(k in line.lower() for k in ['tax invoice', 'bill of supply', 'invoice', 'gstin', 'date', 'page', 'vendor:']):
                if len(line) > 3 and not re.match(r'^\d+$', line):
                    vendor_name = line
                    break

        # Vendor explicit label match
        vendor_label_match = re.search(r'(?:Vendor|Supplier|Seller|From)[\s:]*([A-Za-z0-9\s&\.\,]{3,50})', text, re.IGNORECASE)
        if vendor_label_match:
            vendor_name = vendor_label_match.group(1).splitlines()[0].strip()

        # Customer / Billed To Name
        billed_to_match = re.search(r'(?:Billed\s*To|Bill\s*To|Customer\s*Name|Buyer)[\s:]*([A-Za-z0-9\s&\.\,]{3,50})', text, re.IGNORECASE)
        if billed_to_match:
            customer_name = billed_to_match.group(1).splitlines()[0].strip()

        company_name = customer_name or vendor_name or "Not Found"

        return {
            "vendor_name": vendor_name or "Not Found",
            "customer_name": customer_name or "Not Found",
            "company_name": company_name
        }

    @staticmethod
    def _extract_addresses(text: str) -> Dict[str, Optional[str]]:
        """Extracts Billing Address and Shipping Address blocks."""
        billing_addr = None
        shipping_addr = None

        bill_match = re.search(r'(?:Billing\s*Address)[\s:]*([^\n]+(?:\n[^\n]+)?)', text, re.IGNORECASE)
        if bill_match:
            billing_addr = bill_match.group(1).strip().replace('\n', ', ')
        else:
            bill_match2 = re.search(r'(?:Billed\s*To|Bill\s*To)[\s:]*([^\n]+\n[^\n]+)', text, re.IGNORECASE)
            if bill_match2:
                billing_addr = bill_match2.group(1).strip().replace('\n', ', ')

        ship_match = re.search(r'(?:Shipping\s*Address)[\s:]*([^\n]+(?:\n[^\n]+)?)', text, re.IGNORECASE)
        if ship_match:
            shipping_addr = ship_match.group(1).strip().replace('\n', ', ')
        else:
            ship_match2 = re.search(r'(?:Shipped\s*To|Ship\s*To)[\s:]*([^\n]+\n[^\n]+)', text, re.IGNORECASE)
            if ship_match2:
                shipping_addr = ship_match2.group(1).strip().replace('\n', ', ')

        return {
            "billing_address": billing_addr,
            "shipping_address": shipping_addr
        }
