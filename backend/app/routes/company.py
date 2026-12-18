from flask import Blueprint
from flask_jwt_extended import jwt_required
from app.controllers.company_controller import CompanyController
from app.utils.security import role_required

company_bp = Blueprint('company', __name__)

@company_bp.route('', methods=['GET'])
@company_bp.route('/', methods=['GET'])
@jwt_required()
def get_companies():
    """GET /api/v1/companies - List companies."""
    return CompanyController.get_companies()

@company_bp.route('', methods=['POST'])
@company_bp.route('/', methods=['POST'])
@jwt_required()
@role_required(['Admin', 'Company'])
def create_company():
    """POST /api/v1/companies - Register a new company."""
    return CompanyController.create_company()

@company_bp.route('/<int:company_id>', methods=['GET'])
@jwt_required()
def get_company_by_id(company_id: int):
    """GET /api/v1/companies/<id> - Fetch company by ID."""
    return CompanyController.get_company_by_id(company_id)
