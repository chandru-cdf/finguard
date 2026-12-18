from flask import request
from flask_jwt_extended import get_jwt_identity, jwt_required
from app.services.auth_service import AuthService
from app.models.user import User
from app.utils.errors import success_response, error_response, APIError

class AuthController:
    """Controller for user authentication HTTP requests."""

    @staticmethod
    def register():
        """POST /api/v1/auth/register"""
        data = request.get_json()
        if not data:
            return error_response("Missing JSON request body.", status_code=400)

        try:
            result = AuthService.register_user(data)
            return success_response(
                data=result,
                message="User registered successfully.",
                status_code=201
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code, errors=e.errors)
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    def login():
        """POST /api/v1/auth/login"""
        data = request.get_json()
        if not data:
            return error_response("Missing JSON request body.", status_code=400)

        try:
            result = AuthService.login_user(data)
            return success_response(
                data=result,
                message="Login successful.",
                status_code=200
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code, errors=e.errors)
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    @jwt_required()
    def get_current_user():
        """GET /api/v1/auth/me"""
        identity = get_jwt_identity()
        user_id = identity.get('user_id') if isinstance(identity, dict) else identity

        user = User.query.get(user_id)
        if not user:
            return error_response("User profile not found.", status_code=404)

        return success_response(data=user.to_dict(), message="User profile retrieved successfully.")
