from flask import Blueprint
from app.controllers.auth_controller import AuthController

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Endpoint: Register a new user."""
    return AuthController.register()

@auth_bp.route('/login', methods=['POST'])
def login():
    """Endpoint: Authenticate user and issue JWT token."""
    return AuthController.login()

@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    """Endpoint: Get current authenticated user profile."""
    return AuthController.get_current_user()

@auth_bp.route('/status', methods=['GET'])
def auth_status():
    """Status verification endpoint."""
    return {
        "module": "Authentication Service",
        "status": "Active & Operational (JWT Enabled)"
    }, 200
