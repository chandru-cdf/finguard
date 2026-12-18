import os
import sys
import hashlib
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

# Add backend root to sys.path
sys.path.insert(0, os.path.dirname(__file__))

def create_synthetic_test_images(upload_dir: str):
    """Creates synthetic invoice image files simulating Phase 8 forgery scenarios."""
    os.makedirs(upload_dir, exist_ok=True)
    width, height = 1200, 1600

    def draw_base_invoice(title: str = "TAX INVOICE"):
        img = Image.new('RGB', (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        try:
            font_lg = ImageFont.truetype("arial.ttf", 36)
            font_md = ImageFont.truetype("arial.ttf", 26)
            font_sm = ImageFont.truetype("arial.ttf", 20)
        except Exception:
            font_lg = ImageFont.load_default()
            font_md = ImageFont.load_default()
            font_sm = ImageFont.load_default()

        draw.text((80, 80), title, fill=(0, 0, 0), font=font_lg)
        draw.text((80, 140), "Vendor: Apex Global Logistics Pvt Ltd", fill=(0, 0, 0), font=font_md)
        draw.text((80, 180), "GSTIN: 22ABCDE1234F1Z5", fill=(0, 0, 0), font=font_md)
        draw.text((700, 140), "Invoice No: INV-2026-888", fill=(0, 0, 0), font=font_md)
        draw.text((700, 180), "Date: 15/08/2026", fill=(0, 0, 0), font=font_md)

        draw.line([(80, 240), (1120, 240)], fill=(0, 0, 0), width=2)
        draw.text((80, 280), "Billed To: FinGuard Enterprise Corp", fill=(0, 0, 0), font=font_md)

        draw.line([(80, 360), (1120, 360)], fill=(0, 0, 0), width=2)
        draw.text((100, 390), "Description", fill=(0, 0, 0), font=font_md)
        draw.text((850, 390), "Amount (INR)", fill=(0, 0, 0), font=font_md)
        draw.line([(80, 430), (1120, 430)], fill=(0, 0, 0), width=2)

        draw.text((100, 470), "Enterprise Security Platform", fill=(0, 0, 0), font=font_sm)
        draw.text((850, 470), "INR 50,000.00", fill=(0, 0, 0), font=font_sm)

        draw.line([(80, 800), (1120, 800)], fill=(0, 0, 0), width=2)
        draw.text((650, 830), "Taxable Amount: INR 50,000.00", fill=(0, 0, 0), font=font_md)
        draw.text((650, 870), "CGST @ 9%: INR 4,500.00", fill=(0, 0, 0), font=font_md)
        draw.text((650, 910), "SGST @ 9%: INR 4,500.00", fill=(0, 0, 0), font=font_md)
        draw.text((650, 950), "Total Tax: INR 9,000.00", fill=(0, 0, 0), font=font_md)
        draw.line([(650, 1000), (1120, 1000)], fill=(0, 0, 0), width=2)
        draw.text((650, 1020), "Grand Total: INR 59,000.00", fill=(0, 0, 0), font=font_lg)

        return img

    paths = {}

    # 1. Original Clean Invoice
    img1 = draw_base_invoice()
    p1 = os.path.join(upload_dir, "test_tamp_1_original.png")
    img1.save(p1)
    paths['original'] = p1

    # 2. Screenshot of Invoice (simulated slight downscaling + border)
    p2 = os.path.join(upload_dir, "test_tamp_2_screenshot.png")
    img2 = img1.resize((900, 1200), Image.Resampling.LANCZOS)
    img2.save(p2)
    paths['screenshot'] = p2

    # 3. Edited Invoice (Spliced patch coverup with forged number)
    img3 = draw_base_invoice()
    draw3 = ImageDraw.Draw(img3)
    # Paste shaded mask patch box over Grand Total area before writing forged number
    draw3.rectangle([(640, 1010), (1120, 1070)], fill=(240, 240, 240))
    try:
        font_lg = ImageFont.truetype("arial.ttf", 36)
    except Exception:
        font_lg = ImageFont.load_default()
    draw3.text((650, 1020), "Grand Total: INR 959,000.00", fill=(20, 20, 20), font=font_lg)
    p3 = os.path.join(upload_dir, "test_tamp_3_edited.png")
    img3.save(p3)
    paths['edited'] = p3

    # 4. Compressed Invoice (High JPEG re-compression artifacts)
    p4 = os.path.join(upload_dir, "test_tamp_4_compressed.jpg")
    img1.save(p4, "JPEG", quality=20)
    paths['compressed'] = p4

    # 5. Modified Image Region (Spliced altered contrast patch with border mask)
    img5 = draw_base_invoice()
    draw5 = ImageDraw.Draw(img5)
    # Draw rectangular coverup patch with border outline simulating pasted image patch
    draw5.rectangle([(700, 450), (1100, 650)], fill=(235, 235, 235), outline=(150, 150, 150), width=2)
    try:
        font_lg = ImageFont.truetype("arial.ttf", 30)
    except Exception:
        font_lg = ImageFont.load_default()
    draw5.text((720, 480), "MODIFIED TEXT REGION", fill=(0, 0, 0), font=font_lg)
    p5 = os.path.join(upload_dir, "test_tamp_5_modified_region.png")
    img5.save(p5)
    paths['modified_region'] = p5

    # 6. Copy-Pasted Content (Cloned signature/stamp region copied to another block)
    img6 = draw_base_invoice()
    # Draw stamp
    draw6 = ImageDraw.Draw(img6)
    draw6.ellipse([(150, 1100), (350, 1300)], outline=(0, 50, 200), width=4)
    draw6.text((180, 1190), "PAID STAMP", fill=(0, 50, 200))
    # Clone stamp to another position
    stamp_crop = img6.crop((150, 1100, 350, 1300))
    img6.paste(stamp_crop, (750, 1100))
    p6 = os.path.join(upload_dir, "test_tamp_6_copy_pasted.png")
    img6.save(p6)
    paths['copy_pasted'] = p6

    # 7. Rotated / Scanned Document
    p7 = os.path.join(upload_dir, "test_tamp_7_scanned.png")
    img7 = img1.rotate(5, expand=True, fillcolor=(240, 240, 240))
    img7.save(p7)
    paths['scanned'] = p7

    # 8. Poor-Quality Document (Heavy Blur)
    p8 = os.path.join(upload_dir, "test_tamp_8_poor_quality.png")
    img8 = img1.filter(ImageFilter.GaussianBlur(radius=3))
    img8.save(p8)
    paths['poor_quality'] = p8

    return paths

def run_phase_8_tampering_tests():
    from app import create_app, db

    app = create_app()
    with app.app_context():
        from app.models import Document, TamperingResult, User
        from app.forensics.image_forensics import DocumentForensicsEngine
        from app.services.tampering_service import TamperingService
        try:
            TamperingResult.__table__.drop(db.engine, checkfirst=True)
        except Exception:
            pass
        db.create_all()

        print("\n========================================================")
        print("   PHASE 8: DOCUMENT TAMPERING & FORGERY DETECTION TESTS")
        print("========================================================")

        upload_dir = app.config['UPLOAD_FOLDER']
        test_file_paths = create_synthetic_test_images(upload_dir)

        user = User.query.first()
        assert user is not None, "Seed user required in DB"

        def create_test_tamp_doc(key: str, file_path: str) -> Document:
            file_name = os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                sha256_hash = hashlib.sha256(f.read()).hexdigest()

            existing_docs = Document.query.filter(
                (Document.file_name == file_name) | (Document.sha256_hash == sha256_hash)
            ).all()
            for existing in existing_docs:
                TamperingResult.query.filter_by(document_id=existing.id).delete()
                db.session.delete(existing)
            if existing_docs:
                db.session.commit()

            doc = Document(
                company_id=user.company_id or 1,
                uploaded_by_user_id=user.id,
                file_name=file_name,
                original_filename=file_name,
                file_path=file_path,
                file_type="image/png" if file_path.endswith('.png') else "image/jpeg",
                file_size=os.path.getsize(file_path),
                sha256_hash=sha256_hash,
                document_category="Financial Statements",
                status="Verified"
            )
            db.session.add(doc)
            db.session.commit()
            return doc

        # Test Case 1: Original Clean Invoice -> Low Suspicion
        print("\n--- Test Case 1: Original Clean Invoice ---")
        d1 = create_test_tamp_doc('original', test_file_paths['original'])
        res1 = TamperingService.run_tampering_analysis(d1.id)
        print(f"Score: {res1['tampering_score']}/100 | Status: {res1['tampering_status']}")
        print(f"Indicators: {res1['detected_indicators']}")
        assert res1['tampering_status'] == 'Low Suspicion', f"Expected Low Suspicion, got {res1['tampering_status']}"

        # Test Case 2: Screenshot Invoice
        print("\n--- Test Case 2: Screenshot Invoice ---")
        d2 = create_test_tamp_doc('screenshot', test_file_paths['screenshot'])
        res2 = TamperingService.run_tampering_analysis(d2.id)
        print(f"Score: {res2['tampering_score']}/100 | Status: {res2['tampering_status']}")

        # Test Case 3: Edited Invoice Patch -> Suspicious / High Suspicion
        print("\n--- Test Case 3: Edited Invoice Patch ---")
        d3 = create_test_tamp_doc('edited', test_file_paths['edited'])
        res3 = TamperingService.run_tampering_analysis(d3.id)
        print(f"Score: {res3['tampering_score']}/100 | Status: {res3['tampering_status']}")
        print(f"Indicators: {res3['detected_indicators']}")
        assert res3['tampering_status'] in ['Suspicious', 'High Suspicion'], f"Expected Suspicious/High, got {res3['tampering_status']}"

        # Test Case 4: Compressed Invoice
        print("\n--- Test Case 4: Compressed Invoice ---")
        d4 = create_test_tamp_doc('compressed', test_file_paths['compressed'])
        res4 = TamperingService.run_tampering_analysis(d4.id)
        print(f"Score: {res4['tampering_score']}/100 | Status: {res4['tampering_status']}")

        # Test Case 5: Modified Image Region
        print("\n--- Test Case 5: Modified Noise Region ---")
        d5 = create_test_tamp_doc('modified_region', test_file_paths['modified_region'])
        res5 = TamperingService.run_tampering_analysis(d5.id)
        print(f"Score: {res5['tampering_score']}/100 | Status: {res5['tampering_status']}")
        print(f"Indicators: {res5['detected_indicators']}")
        assert res5['tampering_status'] in ['Suspicious', 'High Suspicion'], f"Expected Suspicious/High, got {res5['tampering_status']}"

        # Test Case 6: Copy-Pasted Cloned Content
        print("\n--- Test Case 6: Copy-Pasted Content ---")
        d6 = create_test_tamp_doc('copy_pasted', test_file_paths['copy_pasted'])
        res6 = TamperingService.run_tampering_analysis(d6.id)
        print(f"Score: {res6['tampering_score']}/100 | Status: {res6['tampering_status']}")
        print(f"Indicators: {res6['detected_indicators']}")

        # Test Case 7: Rotated / Scanned Document
        print("\n--- Test Case 7: Rotated / Scanned Document ---")
        d7 = create_test_tamp_doc('scanned', test_file_paths['scanned'])
        res7 = TamperingService.run_tampering_analysis(d7.id)
        print(f"Score: {res7['tampering_score']}/100 | Status: {res7['tampering_status']}")

        # Test Case 8: Poor-Quality Document
        print("\n--- Test Case 8: Poor-Quality Document ---")
        d8 = create_test_tamp_doc('poor_quality', test_file_paths['poor_quality'])
        res8 = TamperingService.run_tampering_analysis(d8.id)
        print(f"Score: {res8['tampering_score']}/100 | Status: {res8['tampering_status']}")

        print("\n========================================================")
        print("   ALL PHASE 8 TAMPERING DETECTION TESTS PASSED!        ")
        print("========================================================\n")

if __name__ == '__main__':
    run_phase_8_tampering_tests()
