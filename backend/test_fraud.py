import os
import sys
from datetime import datetime

# Add backend root to sys.path
sys.path.insert(0, os.path.dirname(__file__))

def run_phase_6_fraud_tests():
    from app import create_app, db
    from app.models import Document, ExtractedData, FraudResult, User
    from app.ml.train_isolation_forest import train_and_save_isolation_forest
    from app.ml.fraud_detector import FraudDetector
    from app.services.fraud_service import FraudService

    app = create_app()
    with app.app_context():
        try:
            FraudResult.__table__.drop(db.engine, checkfirst=True)
        except Exception:
            pass
        db.create_all()
        print("\n========================================================")
        print("   PHASE 6: ML FRAUD DETECTION & RISK ASSESSMENT TESTS  ")
        print("========================================================")

        # 1. Train Model & Preprocessor
        print("\n--- Step 1: Training Isolation Forest Model & Saving Artifacts ---")
        train_and_save_isolation_forest()

        detector = FraudDetector()
        assert detector.model is not None, "Isolation Forest model failed to load!"

        # Clean up any test documents from previous runs
        test_docs = Document.query.filter(Document.file_name.like("test_%")).all()
        for td in test_docs:
            ExtractedData.query.filter_by(document_id=td.id).delete()
            FraudResult.query.filter_by(document_id=td.id).delete()
            db.session.delete(td)
        db.session.commit()

        # Ensure seed user exists
        user = User.query.first()
        assert user is not None, "No user found in database!"

        # Helper to create document and OCR record for testing
        def create_test_doc_and_ocr(doc_name: str, ocr_fields: dict) -> Document:
            existing = Document.query.filter_by(file_name=doc_name).first()
            if existing:
                ExtractedData.query.filter_by(document_id=existing.id).delete()
                FraudResult.query.filter_by(document_id=existing.id).delete()
                db.session.delete(existing)
                db.session.commit()

            doc = Document(
                company_id=user.company_id or 1,
                uploaded_by_user_id=user.id,
                file_name=doc_name,
                original_filename=doc_name,
                file_path=os.path.join(app.config['UPLOAD_FOLDER'], doc_name),
                file_type="image/png",
                file_size=1024,
                sha256_hash=f"hash_{doc_name}",
                status="Pending"
            )
            db.session.add(doc)
            db.session.commit()

            ocr_record = ExtractedData(
                document_id=doc.id,
                invoice_number=ocr_fields.get("invoice_number"),
                invoice_date=datetime.strptime(ocr_fields["invoice_date"], '%Y-%m-%d').date() if ocr_fields.get("invoice_date") else None,
                company_name=ocr_fields.get("company_name", "FinGuard Enterprise Corp"),
                vendor_name=ocr_fields.get("vendor_name"),
                customer_name=ocr_fields.get("customer_name"),
                gst_number=ocr_fields.get("gst_number"),
                pan_number=ocr_fields.get("pan_number"),
                total_amount=ocr_fields.get("total_amount"),
                taxable_amount=ocr_fields.get("taxable_amount"),
                cgst=ocr_fields.get("cgst"),
                sgst=ocr_fields.get("sgst"),
                igst=ocr_fields.get("igst"),
                total_tax=ocr_fields.get("total_tax"),
                billing_address=ocr_fields.get("billing_address"),
                shipping_address=ocr_fields.get("shipping_address"),
                extraction_status="Completed",
                confidence_score=90.0,
                quality_label="High Quality"
            )
            db.session.add(ocr_record)
            db.session.commit()
            return doc

        # Test Case 1: Normal Invoice
        print("\n--- Test Case 1: Normal Invoice ---")
        doc1 = create_test_doc_and_ocr("test_normal.png", {
            "invoice_number": "INV-NORMAL-001",
            "invoice_date": "2026-08-01",
            "vendor_name": "Apex Global Logistics",
            "customer_name": "FinGuard Enterprise Corp",
            "gst_number": "22ABCDE1234F1Z5",
            "pan_number": "ABCDE1234F",
            "total_amount": 11800.0,
            "taxable_amount": 10000.0,
            "cgst": 900.0,
            "sgst": 900.0,
            "total_tax": 1800.0,
            "billing_address": "100 Tech Park, Bengaluru"
        })
        res1 = FraudService.run_fraud_analysis(doc1.id)
        print(f"Risk Score: {res1['risk_score']}/100 | Risk Level: {res1['risk_level']} | Status: {res1['fraud_status']}")
        print(f"Reasons: {res1['anomaly_reasons']}")
        assert res1['risk_level'] == 'Low', f"Expected Low Risk, got {res1['risk_level']}"

        # Test Case 2: Duplicate Invoice
        print("\n--- Test Case 2: Duplicate Invoice ---")
        doc2 = create_test_doc_and_ocr("test_duplicate.png", {
            "invoice_number": "INV-NORMAL-001",  # Same as doc1
            "invoice_date": "2026-08-01",
            "vendor_name": "Apex Global Logistics",
            "customer_name": "FinGuard Enterprise Corp",
            "gst_number": "22ABCDE1234F1Z5",
            "pan_number": "ABCDE1234F",
            "total_amount": 11800.0,
            "taxable_amount": 10000.0,
            "cgst": 900.0,
            "sgst": 900.0,
            "total_tax": 1800.0,
            "billing_address": "100 Tech Park, Bengaluru"
        })
        res2 = FraudService.run_fraud_analysis(doc2.id)
        print(f"Risk Score: {res2['risk_score']}/100 | Risk Level: {res2['risk_level']} | Status: {res2['fraud_status']}")
        print(f"Duplicate Flag: {res2['duplicate_flag']} | Duplicate Of Doc #{res2['duplicate_of_document_id']}")
        print(f"Reasons: {res2['anomaly_reasons']}")
        assert res2['duplicate_flag'] == True, "Expected duplicate_flag to be True"

        # Test Case 3: Unusually High Value Outlier Invoice
        print("\n--- Test Case 3: High Value Outlier Invoice ---")
        doc3 = create_test_doc_and_ocr("test_high_amount.png", {
            "invoice_number": "INV-HIGH-999",
            "invoice_date": "2026-08-05",
            "vendor_name": "Apex Global Logistics",
            "customer_name": "FinGuard Enterprise Corp",
            "gst_number": "22ABCDE1234F1Z5",
            "pan_number": "ABCDE1234F",
            "total_amount": 2500000.0, # 25 Lakhs (Unusually high outlier)
            "taxable_amount": 2118644.0,
            "cgst": 190678.0,
            "sgst": 190678.0,
            "total_tax": 381356.0,
            "billing_address": "100 Tech Park, Bengaluru"
        })
        res3 = FraudService.run_fraud_analysis(doc3.id)
        print(f"Risk Score: {res3['risk_score']}/100 | Risk Level: {res3['risk_level']} | Anomaly Score: {res3['anomaly_score']}")
        print(f"Reasons: {res3['anomaly_reasons']}")
        assert res3['risk_level'] in ['Medium', 'High'], f"Expected Medium/High Risk for outlier amount, got {res3['risk_level']}"

        # Test Case 4: Tax-Inconsistent Invoice
        print("\n--- Test Case 4: Tax-Inconsistent Invoice ---")
        doc4 = create_test_doc_and_ocr("test_tax_mismatch.png", {
            "invoice_number": "INV-TAX-ERR",
            "invoice_date": "2026-08-10",
            "vendor_name": "Software Supplies Inc",
            "gst_number": "33BBBCA1111B1Z9",
            "total_amount": 50000.0,
            "taxable_amount": 40000.0,
            "cgst": 2000.0,
            "sgst": 2000.0,
            "total_tax": 9000.0,  # 2000+2000 != 9000 and 40000+9000 != 50000
            "billing_address": "Chennai Tech Corridor"
        })
        res4 = FraudService.run_fraud_analysis(doc4.id)
        print(f"Risk Score: {res4['risk_score']}/100 | Risk Level: {res4['risk_level']} | Tax Mismatch Flag: {res4['tax_mismatch_flag']}")
        print(f"Reasons: {res4['anomaly_reasons']}")
        assert res4['tax_mismatch_flag'] == True, "Expected tax_mismatch_flag to be True"

        # Test Case 5: Missing Critical Fields Invoice
        print("\n--- Test Case 5: Missing Critical Fields Invoice ---")
        doc5 = create_test_doc_and_ocr("test_missing_fields.png", {
            "invoice_number": None,
            "invoice_date": None,
            "vendor_name": None,
            "gst_number": None,
            "total_amount": 1500.0,
            "taxable_amount": None,
            "total_tax": None
        })
        res5 = FraudService.run_fraud_analysis(doc5.id)
        print(f"Risk Score: {res5['risk_score']}/100 | Risk Level: {res5['risk_level']}")
        print(f"Reasons: {res5['anomaly_reasons']}")

        # Test Case 6: Auditor Sign-Off Action Test
        print("\n--- Test Case 6: Auditor Review Action ---")
        rev_res = FraudService.submit_auditor_review(doc3.id, action="Reject", remarks="Rejected due to unverified transaction amount outlier.", auditor_id=user.id)
        print(f"Auditor Action Result: Status={rev_res['status']} | Remarks={rev_res['remarks']}")
        assert rev_res['status'] == 'Rejected', f"Expected Approved status, got {rev_res['status']}"

        print("\n========================================================")
        print("   ALL PHASE 6 FRAUD DETECTION TESTS PASSED!            ")
        print("========================================================\n")

if __name__ == '__main__':
    run_phase_6_fraud_tests()
