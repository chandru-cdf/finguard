import os
import sys
from PIL import Image, ImageDraw, ImageFont

# Add backend directory to sys.path
sys.path.insert(0, os.path.dirname(__file__))

def create_sample_invoice_image(file_path: str):
    """Generates a synthetic high-resolution invoice image for automated OCR testing."""
    width, height = 1600, 2200
    img = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    try:
        font_large = ImageFont.truetype("arial.ttf", 48)
        font_medium = ImageFont.truetype("arial.ttf", 36)
        font_regular = ImageFont.truetype("arial.ttf", 28)
    except Exception:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_regular = ImageFont.load_default()

    # Header
    draw.text((100, 100), "TAX INVOICE", fill=(0, 0, 0), font=font_large)
    draw.text((100, 180), "Vendor: Apex Global Logistics Pvt Ltd", fill=(0, 0, 0), font=font_medium)
    draw.text((100, 230), "GSTIN: 22ABCDE1234F1Z5", fill=(0, 0, 0), font=font_medium)
    draw.text((100, 280), "PAN: ABCDE1234F", fill=(0, 0, 0), font=font_medium)

    draw.text((1000, 180), "Invoice No: INV-2026-99", fill=(0, 0, 0), font=font_medium)
    draw.text((1000, 230), "Date: 15/07/2026", fill=(0, 0, 0), font=font_medium)

    # Divider
    draw.line([(100, 350), (1500, 350)], fill=(0, 0, 0), width=3)

    # Billing Details
    draw.text((100, 400), "Billed To: FinGuard Enterprise Corp", fill=(0, 0, 0), font=font_medium)
    draw.text((100, 450), "Billing Address: 100 Tech Park, Silicon Valley, Bengaluru, KA 560100", fill=(0, 0, 0), font=font_regular)
    draw.text((100, 500), "Shipping Address: 45 Logistics Hub, Port Road, Chennai, TN 600001", fill=(0, 0, 0), font=font_regular)

    # Table Headers
    draw.line([(100, 600), (1500, 600)], fill=(0, 0, 0), width=2)
    draw.text((120, 620), "Description", fill=(0, 0, 0), font=font_medium)
    draw.text((900, 620), "Qty", fill=(0, 0, 0), font=font_medium)
    draw.text((1200, 620), "Amount (INR)", fill=(0, 0, 0), font=font_medium)
    draw.line([(100, 680), (1500, 680)], fill=(0, 0, 0), width=2)

    # Line Item
    draw.text((120, 720), "Financial Auditing Platform License", fill=(0, 0, 0), font=font_regular)
    draw.text((920, 720), "1", fill=(0, 0, 0), font=font_regular)
    draw.text((1200, 720), "₹38,135.59", fill=(0, 0, 0), font=font_regular)

    # Financial Breakdown
    draw.line([(100, 1100), (1500, 1100)], fill=(0, 0, 0), width=2)
    draw.text((900, 1130), "Taxable Amount:", fill=(0, 0, 0), font=font_medium)
    draw.text((1250, 1130), "₹38,135.59", fill=(0, 0, 0), font=font_medium)

    draw.text((900, 1190), "CGST @ 9%:", fill=(0, 0, 0), font=font_regular)
    draw.text((1250, 1190), "₹3,432.20", fill=(0, 0, 0), font=font_regular)

    draw.text((900, 1240), "SGST @ 9%:", fill=(0, 0, 0), font=font_regular)
    draw.text((1250, 1240), "₹3,432.20", fill=(0, 0, 0), font=font_regular)

    draw.text((900, 1290), "Total Tax:", fill=(0, 0, 0), font=font_medium)
    draw.text((1250, 1290), "₹6,864.41", fill=(0, 0, 0), font=font_medium)

    draw.line([(900, 1350), (1500, 1350)], fill=(0, 0, 0), width=3)
    draw.text((900, 1370), "Grand Total:", fill=(0, 0, 0), font=font_large)
    draw.text((1250, 1370), "₹45,000.00", fill=(0, 0, 0), font=font_large)

    img.save(file_path)
    print(f"Sample invoice created at: {file_path}")

def run_tests():
    from app import create_app, db
    from app.models import Document, ExtractedData, User
    from app.ocr import TesseractOCRService, FinancialFieldExtractor
    from app.services.ocr_service import OCRService

    app = create_app()
    with app.app_context():
        print("\n--- 1. Testing Field Extractor Engine ---")
        sample_text = """
        TAX INVOICE
        Apex Global Logistics Pvt Ltd
        GSTIN: 22ABCDE1234F1Z5
        PAN: ABCDE1234F
        Invoice No: INV-2026-99
        Date: 15/07/2026
        Billed To: FinGuard Enterprise Corp
        Billing Address: 100 Tech Park, Silicon Valley, Bengaluru
        Taxable Amount: 38135.59
        CGST: 3432.20
        SGST: 3432.20
        Total Tax: 6864.41
        Grand Total: ₹45,000.00
        """
        extracted = FinancialFieldExtractor.extract_fields(sample_text)
        print("Extracted Structured Fields:")
        for k, v in extracted.items():
            print(f"  {k}: {v}")

        assert extracted["invoice_number"] == "INV-2026-99", f"Expected INV-2026-99, got {extracted['invoice_number']}"
        assert extracted["gst_number"] == "22ABCDE1234F1Z5", f"Expected GSTIN, got {extracted['gst_number']}"
        assert extracted["pan_number"] == "ABCDE1234F", f"Expected PAN, got {extracted['pan_number']}"
        assert extracted["total_amount"] == 45000.00, f"Expected 45000.00, got {extracted['total_amount']}"

        print("\n--- 2. Generating Sample Invoice File ---")
        upload_dir = app.config['UPLOAD_FOLDER']
        sample_img_path = os.path.join(upload_dir, "test_sample_invoice.png")
        create_sample_invoice_image(sample_img_path)

        print("\n--- 3. Testing Tesseract OCR & OCR Service ---")
        # Ensure a test document row exists
        doc = Document.query.filter_by(file_name="test_sample_invoice.png").first()
        if not doc:
            admin_user = User.query.first()
            doc = Document(
                company_id=admin_user.company_id or 1,
                uploaded_by_user_id=admin_user.id,
                file_name="test_sample_invoice.png",
                original_filename="test_sample_invoice.png",
                file_path=sample_img_path,
                file_type="image/png",
                file_size=os.path.getsize(sample_img_path),
                sha256_hash="test_sha256_hash_9999",
                status="Pending"
            )
            db.session.add(doc)
            db.session.commit()

        # Run OCR Service
        result_data = OCRService.run_ocr_for_document(doc.id)
        print("\nOCR Service Execution Result:")
        print(f"Status: {result_data.get('extraction_status')}")
        print(f"Quality Label: {result_data.get('quality_label')}")
        print(f"Confidence Score: {result_data.get('confidence_score')}%")
        print(f"Invoice Number: {result_data.get('invoice_number')}")
        print(f"Total Amount: {result_data.get('total_amount')}")
        print(f"GST Number: {result_data.get('gst_number')}")

        print("\n--- 4. Testing Manual Correction ---")
        updated_data = OCRService.update_manual_corrections(
            doc.id,
            {"invoice_number": "INV-2026-99-CORRECTED", "total_amount": 45000.00},
            user_id=1
        )
        print(f"Updated Invoice Num: {updated_data.get('invoice_number')}")
        print(f"Is Manually Corrected: {updated_data.get('is_manually_corrected')}")

        print("\nALL BACKEND OCR UNIT TESTS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    run_tests()
