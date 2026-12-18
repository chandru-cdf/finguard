from typing import Dict, Any, Optional

class TaxCalculator:
    """
    Tax Calculation Verifier Engine for Invoices.
    Verifies mathematical consistency of CGST, SGST, IGST, Total Tax, Taxable Amount, and Invoice Total.
    """

    TOLERANCE = 1.00  # Allow ₹1.00 tolerance for floating point rounding in financial transactions

    @classmethod
    def verify_tax_calculations(
        cls,
        taxable_amount: Optional[float] = None,
        cgst: Optional[float] = None,
        sgst: Optional[float] = None,
        igst: Optional[float] = None,
        total_tax: Optional[float] = None,
        invoice_total: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Verifies tax calculation math:
        1. CGST + SGST + IGST = Total Tax
        2. Taxable Amount + Total Tax = Invoice Total
        """
        # Convert inputs safely to float or None
        t_amt = cls._to_float(taxable_amount)
        c_tax = cls._to_float(cgst) or 0.0
        s_tax = cls._to_float(sgst) or 0.0
        i_tax = cls._to_float(igst) or 0.0
        tot_tax = cls._to_float(total_tax)
        inv_total = cls._to_float(invoice_total)

        has_cgst_sgst = (cls._to_float(cgst) is not None) or (cls._to_float(sgst) is not None)
        has_igst = (cls._to_float(igst) is not None)

        # Check if critical amounts are missing
        if t_amt is None and inv_total is None and tot_tax is None:
            return {
                "tax_calculation_status": "Missing Amounts",
                "is_correct": False,
                "reason": "Missing required financial figures (taxable amount, tax breakdown, or invoice total).",
                "calculated_total_tax": 0.0,
                "calculated_invoice_total": 0.0,
                "tax_diff": 0.0,
                "total_diff": 0.0
            }

        # Calculate sum of breakdown taxes
        sum_components = c_tax + s_tax + i_tax

        # If total_tax is missing but components exist, infer total_tax
        if tot_tax is None:
            if has_cgst_sgst or has_igst:
                tot_tax = sum_components
            elif t_amt is not None and inv_total is not None:
                tot_tax = max(0.0, inv_total - t_amt)

        # If invoice_total is missing but taxable_amount and total_tax exist, infer invoice_total
        if inv_total is None and t_amt is not None and tot_tax is not None:
            inv_total = t_amt + tot_tax

        # Check 1: Tax Breakdown Sum vs Total Tax
        tax_sum_correct = True
        tax_diff = 0.0
        if (has_cgst_sgst or has_igst) and tot_tax is not None:
            tax_diff = abs(sum_components - tot_tax)
            if tax_diff > cls.TOLERANCE:
                tax_sum_correct = False

        # Check 2: Taxable Amount + Total Tax vs Invoice Total
        invoice_total_correct = True
        total_diff = 0.0
        if t_amt is not None and tot_tax is not None and inv_total is not None:
            expected_total = t_amt + tot_tax
            total_diff = abs(expected_total - inv_total)
            if total_diff > cls.TOLERANCE:
                invoice_total_correct = False

        # Determine overall math status
        if tax_sum_correct and invoice_total_correct:
            status = "Correct"
            reason = "Tax components sum and total invoice math are mathematically correct."
        else:
            status = "Incorrect"
            reasons_list = []
            if not tax_sum_correct:
                reasons_list.append(
                    f"Tax sum discrepancy: CGST ({c_tax:.2f}) + SGST ({s_tax:.2f}) + IGST ({i_tax:.2f}) = {sum_components:.2f}, expected Total Tax {tot_tax:.2f} (Diff: INR {tax_diff:.2f})."
                )
            if not invoice_total_correct:
                reasons_list.append(
                    f"Invoice total discrepancy: Taxable Amount ({t_amt:.2f}) + Total Tax ({tot_tax:.2f}) = {t_amt + tot_tax:.2f}, expected Grand Total {inv_total:.2f} (Diff: INR {total_diff:.2f})."
                )
            reason = " | ".join(reasons_list)

        return {
            "tax_calculation_status": status,
            "is_correct": (status == "Correct"),
            "reason": reason,
            "calculated_total_tax": round(sum_components if (has_cgst_sgst or has_igst) else (tot_tax or 0.0), 2),
            "calculated_invoice_total": round((t_amt or 0.0) + (tot_tax or 0.0), 2),
            "tax_diff": round(tax_diff, 2),
            "total_diff": round(total_diff, 2)
        }

    @staticmethod
    def _to_float(val: Any) -> Optional[float]:
        """Safely convert value to float or return None."""
        if val is None:
            return None
        try:
            f = float(val)
            return f
        except (ValueError, TypeError):
            return None
