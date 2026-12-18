from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.services.blockchain_service import BlockchainService
from app.utils.errors import success_response, error_response

blockchain_bp = Blueprint('blockchain', __name__)

@blockchain_bp.route('/status', methods=['GET'])
def blockchain_status():
    """GET /api/v1/blockchain/status - Health check endpoint for Blockchain Service."""
    w3, is_connected = BlockchainService.get_web3_instance()
    return jsonify({
        "module": "Blockchain Audit & Document Integrity Service",
        "status": "Connected" if is_connected else "Offline (Using Dev Mode)",
        "web3_connected": is_connected
    }), 200


@blockchain_bp.route('/register/<int:document_id>', methods=['POST'])
@blockchain_bp.route('/documents/<int:document_id>/anchor', methods=['POST'])
@jwt_required()
def register_document(document_id: int):
    """
    POST /api/v1/blockchain/register/<document_id>
    Generate document SHA-256 hash, register hash on Ganache smart contract,
    and save transaction details in MySQL database.
    """
    try:
        record = BlockchainService.register_document_on_blockchain(document_id)
        return success_response(
            data=record,
            message="Document SHA-256 hash registered on blockchain successfully.",
            status_code=201
        )
    except ValueError as e:
        return error_response(message=str(e), status_code=444 if "not found" in str(e).lower() else 404)
    except FileNotFoundError as e:
        return error_response(message=str(e), status_code=404)
    except Exception as e:
        return error_response(message=f"Blockchain registration error: {str(e)}", status_code=500)


@blockchain_bp.route('/<int:document_id>', methods=['GET'])
@blockchain_bp.route('/documents/<int:document_id>', methods=['GET'])
@jwt_required()
def get_blockchain_record(document_id: int):
    """
    GET /api/v1/blockchain/<document_id>
    Retrieve blockchain registration information for a document.
    """
    try:
        record = BlockchainService.get_blockchain_record(document_id)
        return success_response(
            data=record,
            message="Blockchain record retrieved successfully."
        )
    except ValueError as e:
        return error_response(message=str(e), status_code=404)
    except Exception as e:
        return error_response(message=f"Error fetching blockchain record: {str(e)}", status_code=500)


@blockchain_bp.route('/verify/<int:document_id>', methods=['POST'])
@blockchain_bp.route('/documents/<int:document_id>/verify', methods=['POST'])
@jwt_required()
def verify_document(document_id: int):
    """
    POST /api/v1/blockchain/verify/<document_id>
    Recalculate current document SHA-256 hash, retrieve original blockchain hash,
    and compare both to return status: VERIFIED or TAMPERED.
    """
    try:
        verification = BlockchainService.verify_document_integrity(document_id)
        return success_response(
            data=verification,
            message=f"Document integrity status: {verification['status']}"
        )
    except ValueError as e:
        return error_response(message=str(e), status_code=404)
    except FileNotFoundError as e:
        return error_response(message=str(e), status_code=404)
    except Exception as e:
        return error_response(message=f"Blockchain verification error: {str(e)}", status_code=500)
