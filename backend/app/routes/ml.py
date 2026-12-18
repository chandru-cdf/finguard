from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.controllers.fraud_controller import FraudController

ml_bp = Blueprint('ml', __name__)

@ml_bp.route('/status', methods=['GET'])
def ml_status():
    """GET /api/v1/ml/status - Service status check."""
    return jsonify({
        "module": "Machine Learning Fraud Detection Service",
        "algorithm": "Isolation Forest (scikit-learn)",
        "status": "Operational"
    }), 200

@ml_bp.route('/documents/<int:doc_id>/fraud-check', methods=['GET'])
@ml_bp.route('/documents/<int:doc_id>/fraud-analysis', methods=['POST'])
@jwt_required()
def run_fraud_check(doc_id: int):
    return FraudController.get_fraud_result(doc_id)

@ml_bp.route('/fraud-alerts', methods=['GET'])
@jwt_required()
def get_ml_fraud_alerts():
    return FraudController.get_fraud_alerts()

