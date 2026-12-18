import cv2
import numpy as np
from PIL import Image

class ImagePreprocessor:
    """
    Modular OpenCV-based image preprocessing pipeline for financial document OCR.
    Steps:
    1. Resize image to optimal target DPI/resolution
    2. Convert to grayscale
    3. Noise removal using Gaussian / Bilateral filtering
    4. Adaptive thresholding / Otsu thresholding for crisp contrast
    5. Image sharpening (Unsharp mask / Laplacian kernel)
    6. Deskewing via contour minAreaRect rotation
    """

    @staticmethod
    def preprocess_image(image_input, target_width: int = 2000) -> np.ndarray:
        """
        Executes complete modular preprocessing pipeline on input image (PIL Image, numpy array, or image file path).
        Returns preprocessed OpenCV BGR/Grayscale image array.
        """
        # Convert input to numpy BGR array
        img = ImagePreprocessor._load_cv2_image(image_input)
        if img is None:
            raise ValueError("Unable to load or parse input image for preprocessing.")

        # 1. Resize image preserving aspect ratio
        img = ImagePreprocessor.resize_image(img, target_width=target_width)

        # 2. Convert to Grayscale
        gray = ImagePreprocessor.convert_grayscale(img)

        # 3. Deskew image (align text lines horizontally)
        gray_deskewed = ImagePreprocessor.deskew(gray)

        # 4. Noise removal
        denoised = ImagePreprocessor.remove_noise(gray_deskewed)

        # 5. Image sharpening
        sharpened = ImagePreprocessor.sharpen(denoised)

        # 6. Adaptive thresholding (Binarization)
        binary = ImagePreprocessor.apply_thresholding(sharpened)

        return binary

    @staticmethod
    def _load_cv2_image(image_input) -> np.ndarray:
        """Helper to convert various image input formats into an OpenCV BGR numpy array."""
        if isinstance(image_input, str):
            img = cv2.imread(image_input)
            return img
        elif isinstance(image_input, Image.Image):
            rgb = np.array(image_input.convert('RGB'))
            return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        elif isinstance(image_input, np.ndarray):
            return image_input
        return None

    @staticmethod
    def resize_image(img: np.ndarray, target_width: int = 2000) -> np.ndarray:
        """Resizes image to standard width preserving aspect ratio for optimal OCR accuracy."""
        h, w = img.shape[:2]
        if w >= target_width or w == 0:
            return img
        scaling_factor = target_width / float(w)
        new_height = int(h * scaling_factor)
        return cv2.resize(img, (target_width, new_height), interpolation=cv2.INTER_CUBIC)

    @staticmethod
    def convert_grayscale(img: np.ndarray) -> np.ndarray:
        """Converts BGR image to single-channel Grayscale."""
        if len(img.shape) == 2:
            return img
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    @staticmethod
    def remove_noise(gray: np.ndarray) -> np.ndarray:
        """Removes background noise using median blur or bilateral filtering."""
        # Fast NlMeans Denoising preserves text edges better than simple Gaussian blur
        try:
            return cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
        except Exception:
            return cv2.medianBlur(gray, 3)

    @staticmethod
    def sharpen(gray: np.ndarray) -> np.ndarray:
        """Applies sharpening kernel to enhance fine text edges."""
        kernel = np.array([[0, -1, 0],
                           [-1, 5, -1],
                           [0, -1, 0]], dtype=np.float32)
        return cv2.filter2D(gray, -1, kernel)

    @staticmethod
    def apply_thresholding(gray: np.ndarray) -> np.ndarray:
        """Applies Otsu's thresholding combined with Gaussian blur for high contrast binary text."""
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh

    @staticmethod
    def deskew(gray: np.ndarray) -> np.ndarray:
        """Detects document rotation angle and deskews (rotates back to horizontal)."""
        try:
            # Invert image (white text on black background for contour analysis)
            inv = cv2.bitwise_not(gray)
            thresh = cv2.threshold(inv, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

            # Find non-zero points
            pts = cv2.findNonZero(thresh)
            if pts is None:
                return gray

            # Find minAreaRect angle
            rect = cv2.minAreaRect(pts)
            angle = rect[-1]

            # Correct angle range (-90 to +90 degrees)
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle

            # Do not rotate if angle is negligible (< 0.5 degrees) or extreme (> 45 degrees)
            if abs(angle) < 0.5 or abs(angle) > 45:
                return gray

            (h, w) = gray.shape[:2]
            center = (w // 2, h // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            return rotated
        except Exception:
            return gray
