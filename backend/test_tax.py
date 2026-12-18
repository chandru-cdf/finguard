import os
import sys
from datetime import datetime

# Add backend root to sys.path
sys.path.insert(0, os.path.dirname(__file__))

def run_phase_7_tax_tests():
    from app import create_app, db
    from app.models import Document, ExtractedData, TaxCompliance, User
    from app.tax.gst_validator import GSTValidator
    from app.tax.tax_calculator import TaxCalculator
    from app.tax.compliance_checker import TaxComplianceChecker
    from app.services.tax_service import TaxComplianceService

    app = create_app()
    with app.app_context():
        try:
            TaxCompliance.__table__.drop(db.engine, checkfirst=True)
        except Exception:
            pass
        db.create_all()

        print("\n========================================================")
        print("   PHASE 7: TAX COMPLIANCE & GST VALIDATION TESTS      ")
        print("========================================================")

        # ---------------------------------------------------------------------
        # Part A: Direct Unit Tests on GSTValidator & TaxCalculator
        # ---------------------------------------------------------------------
        print("\n--- Part A: GSTValidator Unit Tests ---")
        v1 = GSTValidator.validate_gst("22ABCDE1234F1Z5")
        print(f"Valid GSTIN (22ABCDE1234F1Z5): status={v1['status']} is_valid={v1['is_valid']}")
        assert v1['status'] == 'Valid Format', f"Expected Valid Format, got {v1['status']}"

        v2 = GSTValidator.validate_gst("INVALID_GSTIN_123")
        print(f"Invalid GSTIN: status={v2['status']} reason={v2['reason']}")
        assert v2['status'] == 'Invalid Format', f"Expected Invalid Format, got {v2['status']}"

        v3 = GSTValidator.validate_gst(None)
        print(f"Missing GSTIN: status={v3['status']}")
        assert v3['status'] == 'Missing GST', f"Expected Missing GST, got {v3['status']}"

        print("\n--- Part A: TaxCalculator Unit Tests ---")
        tc1 = TaxCalculator.verify_tax_calculations(
            taxable_amount=10000.00,
            cgst=900.00,
            sgst=900.00,
            igst=0.00,
            total_tax=1800.00,
            invoice_total=11800.00
        )
        print(f"Correct Tax Math: status={tc1['tax_calculation_status']} is_correct={tc1['is_correct']}")
        assert tc1['tax_calculation_status'] == 'Correct', f"Expected Correct, got {tc1['tax_calculation_status']}"

        tc2 = TaxCalculator.verify_tax_calculations(
            taxable_amount=10000.00,
            cgst=900.00,
            sgst=900.00,
            igst=0.00,
            total_tax=2500.00, # Incorrect total tax
            invoice_total=11800.00
        )
        print(f"Mismatch Tax Math: status={tc2['tax_calculation_status']} reason={tc2['reason']}")
        assert tc2['tax_calculation_status'] == 'Incorrect', f"Expected Incorrect, got {tc2['tax_calculation_status']}"

        # ---------------------------------------------------------------------
        # Part B: 7 Integration Scenarios Required by Specification
        # ---------------------------------------------------------------------

        # Clean up test documents
        test_docs = Document.query.filter(Document.file_name.like("test_tax_%")).all()
        for td in test_docs:
            ExtractedData.query.filter_by(document_id=td.id).delete()
            TaxCompliance.query.filter_by(document_id=td.id).delete()
            db.session.delete(td)
        db.session.commit()

        user = User.query.first()
        assert user is not None, "Seed user required in DB"

        def create_test_tax_doc(file_name: str, ocr_data: dict) -> Document:
            existing = Document.query.filter_by(file_name=file_name).first()
            if existing:
                ExtractedData.query.filter_by(document_id=existing.id).delete()
                TaxCompliance.query.filter_by(document_id=existing.id).delete()
                db.session.delete(existing)
                db.session.commit()

            doc = Document(
                company_id=user.company_id or 1,
                uploaded_by_user_id=user.id,
                file_name=file_name,
                original_filename=file_name,
                file_path=os.path.join(app.config['UPLOAD_FOLDER'], file_name),
                file_type="image/png",
                file_size=1024,
                sha256_hash=f"hash_{file_name}",
                status="Verified"
            )
            db.session.add(doc)
            db.session.commit()

            ocr = ExtractedData(
                document_id=doc.id,
                invoice_number=ocr_data.get('invoice_number', 'INV-2026-101'),
                invoice_date=datetime.now().date(),
                vendor_name=ocr_data.get('vendor_name', 'Apex Global Logistics'),
                gst_number=ocr_data.get('gst_number'),
                total_amount=ocr_data.get('total_amount'),
                taxable_amount=ocr_data.get('taxable_amount'),
                cgst=ocr_data.get('cgst'),
                sgst=ocr_data.get('sgst'),
                igst=ocr_data.get('igst'),
                total_tax=ocr_data.get('total_tax'),
                extraction_status="Completed"
            )
            db.session.add(ocr)
            db.session.commit()
            return doc

        # Scenario 1: Valid GST + Correct Tax Calculation -> COMPLIANT
        print("\n--- Scenario 1: Valid GST + Correct Tax Calculation ---")
        doc1 = create_test_tax_doc("test_tax_valid.png", {
            "gst_number": "22ABCDE1234F1Z5",
            "taxable_amount": 38135.59,
            "cgst": 3432.20,
            "sgst": 3432.20,
            "igst": 0.00,
            "total_tax": 6864.40,
            "total_amount": 45000.00
        })
        res1 = TaxComplianceService.run_tax_validation(doc1.id)
        print(f"Compliance Status: {res1['compliance_status']} | GST Status: {res1['gst_status']} | Reason: {res1['compliance_reason']}")
        assert res1['compliance_status'] == 'COMPLIANT', f"Expected COMPLIANT, got {res1['compliance_status']}"

        # Scenario 2: Invalid GST Format -> NON-COMPLIANT
        print("\n--- Scenario 2: Invalid GST Format ---")
        doc2 = create_test_tax_doc("test_tax_invalid_gst.png", {
            "gst_number": "99INVALID1234F1Z9",
            "taxable_amount": 1000.00,
            "cgst": 90.00,
            "sgst": 90.00,
            "total_tax": 180.00,
            "total_amount": 1180.00
        })
        res2 = TaxComplianceService.run_tax_validation(doc2.id)
        print(f"Compliance Status: {res2['compliance_status']} | GST Status: {res2['gst_status']} | Reason: {res2['compliance_reason']}")
        assert res2['compliance_status'] == 'NON-COMPLIANT', f"Expected NON-COMPLIANT, got {res2['compliance_status']}"

        # Scenario 3: Missing GST -> NEEDS REVIEW
        print("\n--- Scenario 3: Missing GST ---")
        doc3 = create_test_tax_doc("test_tax_missing_gst.png", {
            "gst_number": None,
            "taxable_amount": 5000.00,
            "cgst": 450.00,
            "sgst": 450.00,
            "total_tax": 900.00,
            "total_amount": 5900.00
        })
        res3 = TaxComplianceService.run_tax_validation(doc3.id)
        print(f"Compliance Status: {res3['compliance_status']} | GST Status: {res3['gst_status']} | Reason: {res3['compliance_reason']}")
        assert res3['compliance_status'] == 'NEEDS REVIEW', f"Expected NEEDS REVIEW, got {res3['compliance_status']}"

        # Scenario 4: Incorrect CGST/SGST Calculation -> NON-COMPLIANT
        print("\n--- Scenario 4: Incorrect CGST/SGST Calculation ---")
        doc4 = create_test_tax_doc("test_tax_bad_cgst.png", {
            "gst_number": "33BBBCA1111B1Z9",
            "taxable_amount": 10000.00,
            "cgst": 500.00,  # 500 + 900 != 1800 total tax
            "sgst": 900.00,
            "total_tax": 1800.00,
            "total_amount": 11800.00
        })
        res4 = TaxComplianceService.run_tax_validation(doc4.id)
        print(f"Compliance Status: {res4['compliance_status']} | Tax Math Status: {res4['tax_calculation_status']} | Reason: {res4['compliance_reason']}")
        assert res4['compliance_status'] == 'NON-COMPLIANT', f"Expected NON-COMPLIANT, got {res4['compliance_status']}"

        # Scenario 5: Incorrect Total Invoice Amount -> NON-COMPLIANT
        print("\n--- Scenario 5: Incorrect Total Amount ---")
        doc5 = create_test_tax_doc("test_tax_bad_total.png", {
            "gst_number": "33BBBCA1111B1Z9",
            "taxable_amount": 10000.00,
            "cgst": 900.00,
            "sgst": 900.00,
            "total_tax": 1800.00,
            "total_amount": 15000.00 # 10000 + 1800 != 15000
        })
        res5 = TaxComplianceService.run_tax_validation(doc5.id)
        print(f"Compliance Status: {res5['compliance_status']} | Reason: {res5['compliance_reason']}")
        assert res5['compliance_status'] == 'NON-COMPLIANT', f"Expected NON-COMPLIANT, got {res5['compliance_status']}"

        # Scenario 6: Inter-state IGST Invoice -> COMPLIANT
        print("\n--- Scenario 6: Inter-State IGST Invoice ---")
        doc6 = create_test_tax_doc("test_tax_igst.png", {
            "gst_number": "27AAAAA0000A1Z5",
            "taxable_amount": 20000.00,
            "cgst": 0.00,
            "sgst": 0.00,
            "igst": 3600.00,
            "total_tax": 3600.00,
            "total_amount": 23600.00
        })
        res6 = TaxComplianceService.run_tax_validation(doc6.id)
        print(f"Compliance Status: {res6['compliance_status']} | Reason: {res6['compliance_reason']}")
        assert res6['compliance_status'] == 'COMPLIANT', f"Expected COMPLIANT, got {res6['compliance_status']}"

        # Scenario 7: Rounding Differences Tolerance -> COMPLIANT
        print("\n--- Scenario 7: Rounding Differences Tolerance ---")
        doc7 = create_test_tax_doc("test_tax_rounding.png", {
            "gst_number": "22ABCDE1234F1Z5",
            "taxable_amount": 1000.33,
            "cgst": 90.03,
            "sgst": 90.03,
            "total_tax": 180.05,  # 0.01 rounding difference within INR 1.00 tolerance
            "total_amount": 1180.38
        })
        res7 = TaxComplianceService.run_tax_validation(doc7.id)
        print(f"Compliance Status: {res7['compliance_status']} | Reason: {res7['compliance_reason']}")
        assert res7['compliance_status'] == 'COMPLIANT', f"Expected COMPLIANT, got {res7['compliance_status']}"

        print("\n========================================================")
        print("   ALL PHASE 7 TAX COMPLIANCE TESTS PASSED!            ")
        print("========================================================\n")

if __name__ == '__main__':
    run_phase_7_tax_tests()
