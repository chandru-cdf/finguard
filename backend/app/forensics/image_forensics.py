import os
import io
import math
import logging
from typing import Dict, Any, List, Tuple
import numpy as np
import cv2
from PIL import Image, ImageChops, ImageEnhance

logger = logging.getLogger(__name__)

class DocumentForensicsEngine:
    """
    Digital Document Forensics & Tampering Detection Engine (Phase 8).
    Applies computer vision (OpenCV) & digital image forensics:
    1. Error Level Analysis (ELA) for compression inconsistency
    2. Noise level inconsistency detection (Laplacian Variance grid)
    3. Copy-paste / duplicated region detection (ORB feature matching)
    4. Text-region & font edge density inconsistency
    5. Suspicious contrast masks & region anomalies
    6. Metadata & editing software header inspection
    """

    SUSPICIOUS_SOFTWARE_KEYWORDS = [
        'photoshop', 'gimp', 'canva', 'paint.net', 'pixlr', 'inkscape',
        'illustrator', 'acrobat', 'pdfedit', 'pdf-xchange', 'sejda', 'ilovepdf',
        'smallpdf', 'editor', 'foxit'
    ]

    @classmethod
    def analyze_document_integrity(cls, file_path: str, reference_hash: str = None) -> Dict[str, Any]:
        """
        Executes document forensics analysis on input file path (PDF or Image).

        Returns:
            {
                "tampering_score": int (0-100),
                "tampering_status": "Low Suspicion" | "Suspicious" | "High Suspicion" | "Needs Manual Review",
                "detected_indicators": List[str],
                "analysis_summary": str,
                "forensic_details": Dict
            }
        """
        if not os.path.exists(file_path):
            return cls._fallback_response("File not found on server disk.")

        indicators: List[str] = []
        score_components: List[Tuple[str, int]] = []

        # Step 1: Metadata & File Structure Analysis
        meta_res = cls._analyze_metadata(file_path)
        if meta_res.get('suspicious_software'):
            software = meta_res.get('software_name', 'Editing Tool')
            indicators.append(f"Editing software signature detected in document metadata ({software}).")
            score_components.append(("Editing Software Signature", 25))

        # Step 2: Load document page as OpenCV BGR numpy array
        cv_img, pil_img, page_count = cls._load_image(file_path)
        if cv_img is None:
            indicators.append("Document could not be processed as visual image for pixel forensics.")
            return {
                "tampering_score": 40,
                "tampering_status": "Needs Manual Review",
                "detected_indicators": indicators,
                "analysis_summary": "Document format structure requires manual auditor inspection.",
                "forensic_details": {}
            }

        # Step 3: Error Level Analysis (ELA) - Compression Inconsistency
        ela_res = cls._perform_ela(pil_img)
        if ela_res.get('is_inconsistent'):
            indicators.append(f"Inconsistent compression detected (ELA mean diff: {ela_res['mean_diff']:.2f}, peak diff: {ela_res['max_diff']:.2f}).")
            score_components.append(("Compression Inconsistency (ELA)", 25))

        # Step 4: Noise Level Inconsistency (Grid Laplacian Variance Analysis)
        noise_res = cls._analyze_noise_inconsistency(cv_img)
        if noise_res.get('is_inconsistent'):
            indicators.append(f"Noise level variance anomaly detected across document regions (Variance StdDev: {noise_res['std_dev']:.2f}).")
            score_components.append(("Noise Variance Anomaly", 35))

        # Step 5: Copy-Paste / Duplicated Region Detection (ORB Feature Matching)
        dup_res = cls._detect_duplicated_regions(cv_img)
        if dup_res.get('cloned_regions_detected'):
            indicators.append(f"Possible copy-pasted or duplicated content region detected ({dup_res['match_count']} matching descriptors).")
            score_components.append(("Cloned Region Match", 25))

        # Step 6: Text Region & Font Edge Discontinuity
        font_res = cls._analyze_text_region_inconsistency(cv_img)
        if font_res.get('is_inconsistent'):
            indicators.append("Text-region & font boundary inconsistency detected.")
            score_components.append(("Text Region Inconsistency", 25))

        # Step 7: Suspicious Contrast Masking (White Patch / Rectangular Cover-ups)
        mask_res = cls._detect_suspicious_masks(cv_img)
        if mask_res.get('mask_detected'):
            indicators.append("Suspicious edited or masked rectangular region detected.")
            score_components.append(("Masked Patch Anomaly", 35))

        # Compute total suspicion score (capped at 100)
        total_score = sum(pts for _, pts in score_components)
        total_score = min(100, max(0, total_score))

        # Classification based on specification:
        # 0–30: Low Suspicion
        # 31–70: Suspicious
        # 71–100: High Suspicion
        if total_score >= 71:
            status = "High Suspicion"
            recommendation = "High risk of digital alteration. Manual Auditor Review Required."
        elif total_score >= 31:
            status = "Suspicious"
            recommendation = "Multiple document anomalies detected. Recommended for Manual Auditor Review."
        else:
            status = "Low Suspicion"
            recommendation = "No significant digital tampering detected. Document appears genuine."

        if not indicators:
            indicators.append("No obvious digital manipulation indicators detected.")

        summary = f"Forensic analysis status: {status} (Tampering Score: {total_score}/100). {recommendation}"

        return {
            "tampering_score": total_score,
            "tampering_status": status,
            "detected_indicators": indicators,
            "analysis_summary": summary,
            "forensic_details": {
                "score_breakdown": score_components,
                "ela": ela_res,
                "noise": noise_res,
                "duplicated_regions": dup_res,
                "text_inconsistency": font_res,
                "masks": mask_res,
                "metadata": meta_res
            }
        }

    @classmethod
    def _analyze_metadata(cls, file_path: str) -> Dict[str, Any]:
        """Inspects file EXIF data or PDF Producer string for digital editing software."""
        ext = os.path.splitext(file_path)[1].lower()
        software_found = None

        if ext == '.pdf':
            try:
                import pypdf
                reader = pypdf.PdfReader(file_path)
                meta = reader.metadata or {}
                producer = str(meta.get('/Producer', '')).lower()
                creator = str(meta.get('/Creator', '')).lower()
                mod = str(meta.get('/ModDate', ''))

                combined_meta = f"{producer} {creator}"
                for kw in cls.SUSPICIOUS_SOFTWARE_KEYWORDS:
                    if kw in combined_meta:
                        software_found = kw.capitalize()
                        break
            except Exception as e:
                logger.debug(f"PDF metadata inspection notice: {e}")
        else:
            try:
                with Image.open(file_path) as img:
                    exif = img.getexif()
                    if exif:
                        for tag_id, value in exif.items():
                            val_str = str(value).lower()
                            for kw in cls.SUSPICIOUS_SOFTWARE_KEYWORDS:
                                if kw in val_str:
                                    software_found = kw.capitalize()
                                    break
            except Exception as e:
                logger.debug(f"Image EXIF inspection notice: {e}")

        return {
            "suspicious_software": software_found is not None,
            "software_name": software_found
        }

    @classmethod
    def _load_image(cls, file_path: str) -> Tuple[Any, Any, int]:
        """Loads physical document as OpenCV BGR image and PIL RGB image."""
        ext = os.path.splitext(file_path)[1].lower()

        if ext == '.pdf':
            try:
                from pdf2image import convert_from_path
                pages = convert_from_path(file_path, first_page=1, last_page=1, dpi=150)
                if pages:
                    pil_img = pages[0].convert('RGB')
                    cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                    return cv_img, pil_img, len(pages)
            except Exception:
                pass

            try:
                import pypdf
                reader = pypdf.PdfReader(file_path)
                for page in reader.pages:
                    for img_file in page.images:
                        pil_img = Image.open(io.BytesIO(img_file.data)).convert('RGB')
                        cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                        return cv_img, pil_img, 1
            except Exception:
                pass

            return None, None, 0

        try:
            pil_img = Image.open(file_path).convert('RGB')
            cv_img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            return cv_img, pil_img, 1
        except Exception as e:
            logger.warning(f"Error loading image file {file_path}: {e}")
            return None, None, 0

    @classmethod
    def _perform_ela(cls, pil_img: Image.Image, quality: int = 90) -> Dict[str, Any]:
        """
        Error Level Analysis (ELA).
        Re-compresses image as JPEG at specified quality, then computes absolute difference heatmap.
        Digitally edited regions show higher error level variance compared to original compressed pixels.
        """
        try:
            buffer = io.BytesIO()
            pil_img.save(buffer, 'JPEG', quality=quality)
            buffer.seek(0)
            resaved_img = Image.open(buffer).convert('RGB')

            # Calculate pixel absolute difference
            ela_diff = ImageChops.difference(pil_img, resaved_img)

            # Convert to numpy array for variance analysis
            diff_arr = np.array(ela_diff, dtype=np.float32)
            mean_diff = float(np.mean(diff_arr))
            max_diff = float(np.max(diff_arr))

            # Grid block variance
            h, w, _ = diff_arr.shape
            grid_h, grid_w = max(1, h // 8), max(1, w // 8)
            block_means = []

            for i in range(8):
                for j in range(8):
                    block = diff_arr[i*grid_h:(i+1)*grid_h, j*grid_w:(j+1)*grid_w]
                    if block.size > 0:
                        block_means.append(float(np.mean(block)))

            std_diff = float(np.std(block_means)) if block_means else 0.0

            # Inconsistent if peak diff > 35 and block std dev > 1.2 or mean diff > 3.0
            is_inconsistent = (max_diff > 35.0 and std_diff > 1.2) or (mean_diff > 3.0)

            return {
                "mean_diff": round(mean_diff, 2),
                "max_diff": round(max_diff, 2),
                "std_diff": round(std_diff, 2),
                "is_inconsistent": bool(is_inconsistent)
            }
        except Exception as e:
            logger.warning(f"ELA execution error: {e}")
            return {"mean_diff": 0.0, "max_diff": 0.0, "std_diff": 0.0, "is_inconsistent": False}

    @classmethod
    def _analyze_noise_inconsistency(cls, cv_img: np.ndarray) -> Dict[str, Any]:
        """
        Divides image into an 8x8 grid and measures variance of Laplacian in each region.
        Substantially modified or edited text patches alter local noise distribution.
        """
        try:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            h, w = gray.shape
            grid_h, grid_w = max(1, h // 6), max(1, w // 6)
            variances = []

            for i in range(6):
                for j in range(6):
                    sub = gray[i*grid_h:(i+1)*grid_h, j*grid_w:(j+1)*grid_w]
                    if sub.size > 0:
                        var = cv2.Laplacian(sub, cv2.CV_64F).var()
                        variances.append(var)

            non_blank_vars = [v for v in variances if v > 20.0]
            if not non_blank_vars or len(non_blank_vars) < 2:
                return {"mean_var": 0.0, "std_dev": 0.0, "cv_ratio": 0.0, "is_inconsistent": False}

            arr = np.array(non_blank_vars)
            mean_var = float(np.mean(arr))
            std_dev = float(np.std(arr))
            cv_ratio = std_dev / (mean_var + 1e-5)

            # High cv_ratio across text regions indicates localized noise discrepancy
            is_inconsistent = (cv_ratio > 1.35 and std_dev > 1500.0)

            return {
                "mean_var": round(mean_var, 2),
                "std_dev": round(std_dev, 2),
                "cv_ratio": round(cv_ratio, 2),
                "is_inconsistent": bool(is_inconsistent)
            }
        except Exception as e:
            logger.warning(f"Noise analysis error: {e}")
            return {"mean_var": 0.0, "std_dev": 0.0, "is_inconsistent": False}

    @classmethod
    def _detect_duplicated_regions(cls, cv_img: np.ndarray) -> Dict[str, Any]:
        """
        Uses ORB (Oriented FAST and Rotated BRIEF) feature detector to detect cloned/copy-pasted regions
        where descriptor matches occur between distant non-overlapping spatial blocks.
        """
        try:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            orb = cv2.ORB_create(nfeatures=500)
            kp, des = orb.detectAndCompute(gray, None)

            if des is None or len(kp) < 15:
                return {"cloned_regions_detected": False, "match_count": 0}

            matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
            matches = matcher.match(des, des)

            # Filter out self-matches and find spatially separated matching keypoint pairs
            cloned_pairs = 0
            for m in matches:
                if m.queryIdx != m.trainIdx:
                    pt1 = kp[m.queryIdx].pt
                    pt2 = kp[m.trainIdx].pt
                    dist = math.hypot(pt1[0] - pt2[0], pt1[1] - pt2[1])
                    if dist > 80.0:  # Keypoints separated by at least 80 pixels
                        cloned_pairs += 1

            # If more than 10 identical feature matches across separate regions
            is_cloned = (cloned_pairs >= 10)

            return {
                "cloned_regions_detected": bool(is_cloned),
                "match_count": cloned_pairs
            }
        except Exception as e:
            logger.warning(f"Duplicated region detection error: {e}")
            return {"cloned_regions_detected": False, "match_count": 0}

    @classmethod
    def _analyze_text_region_inconsistency(cls, cv_img: np.ndarray) -> Dict[str, Any]:
        """
        Analyzes bounding contours of text blocks for edge density and background luminance step changes.
        """
        try:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            edge_densities = []

            for c in contours:
                x, y, w, h = cv2.boundingRect(c)
                if 20 <= w <= 400 and 10 <= h <= 100:
                    roi = gray[y:y+h, x:x+w]
                    edges = cv2.Canny(roi, 50, 150)
                    density = float(np.count_nonzero(edges)) / (w * h + 1e-5)
                    edge_densities.append(density)

            if len(edge_densities) < 5:
                return {"is_inconsistent": False, "std_density": 0.0}

            std_density = float(np.std(edge_densities))
            is_inconsistent = (std_density > 0.08)

            return {
                "is_inconsistent": bool(is_inconsistent),
                "std_density": round(std_density, 3)
            }
        except Exception as e:
            logger.warning(f"Text region inconsistency analysis error: {e}")
            return {"is_inconsistent": False, "std_density": 0.0}

    @classmethod
    def _detect_suspicious_masks(cls, cv_img: np.ndarray) -> Dict[str, Any]:
        """
        Detects sharp rectangular contrast masks or localized color/luminance patch cover-ups.
        """
        try:
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            # Find uniform gray/white patch regions embedded over text or image regions
            blur = cv2.GaussianBlur(gray, (5, 5), 0)
            thresh = cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)

            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            suspicious_boxes = 0
            for c in contours:
                x, y, w, h = cv2.boundingRect(c)
                if 40 <= w <= 500 and 15 <= h <= 250:
                    area = w * h
                    contour_area = cv2.contourArea(c)
                    solidity = float(contour_area) / (area + 1e-5)
                    if solidity > 0.85:
                        suspicious_boxes += 1

            mask_detected = (suspicious_boxes >= 1)
            return {
                "mask_detected": bool(mask_detected),
                "suspicious_box_count": suspicious_boxes
            }
        except Exception as e:
            logger.warning(f"Suspicious mask detection error: {e}")
            return {"mask_detected": False, "suspicious_box_count": 0}

    @classmethod
    def _fallback_response(cls, reason: str) -> Dict[str, Any]:
        """Fallback response when document file cannot be opened."""
        return {
            "tampering_score": 0,
            "tampering_status": "Low Suspicion",
            "detected_indicators": [f"Inconclusive analysis: {reason}"],
            "analysis_summary": f"Forensic analysis could not be fully performed ({reason}).",
            "forensic_details": {}
        }
