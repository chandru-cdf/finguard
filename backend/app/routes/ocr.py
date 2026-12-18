from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.controllers.ocr_controller import OCRController
from app.ocr import TesseractOCRService

ocr_bp = Blueprint('ocr', __name__)

@ocr_bp.route('/status', methods=['GET'])
def ocr_status():
    """GET /api/v1/ocr/status - Service status and Tesseract engine availability check."""
    svc = TesseractOCRService()
    installed = svc.verify_tesseract_installed()
    return jsonify({
        "module": "OCR Financial Extraction Service",
        "tesseract_installed": installed,
        "status": "Operational" if installed else "Tesseract binary missing"
    }), 200

@ocr_bp.route('/documents/<int:doc_id>', methods=['POST'])
@jwt_required()
def run_ocr(doc_id: int):
    return OCRController.run_ocr(doc_id)

@ocr_bp.route('/documents/<int:doc_id>', methods=['GET'])
@jwt_required()
def get_ocr(doc_id: int):
    return OCRController.get_ocr_data(doc_id)

@ocr_bp.route('/documents/<int:doc_id>/reprocess', methods=['POST'])
@jwt_required()
def reprocess_ocr(doc_id: int):
    return OCRController.reprocess_ocr(doc_id)

@ocr_bp.route('/documents/<int:doc_id>/raw', methods=['GET'])
@jwt_required()
def get_raw_ocr(doc_id: int):
    return OCRController.get_raw_ocr_text(doc_id)

@ocr_bp.route('/documents/<int:doc_id>', methods=['PUT'])
@jwt_required()
def update_ocr(doc_id: int):
    return OCRController.update_ocr_data(doc_id)

