from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
import bcrypt
from app.models.user import User

def hash_password(password: str) -> str:
    """Hashes plain text password using bcrypt."""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(password: str, hashed_password: str) -> bool:
    """Verifies plain text password against stored bcrypt hash."""
    if not password or not hashed_password:
        return False
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def role_required(allowed_roles: list[str]):
    """
    Decorator enforcing role-based access control (RBAC).
    Usage: @role_required(['Admin', 'Auditor'])
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            identity = get_jwt_identity()
            
            # Retrieve user from DB or identity payload dictionary
            user_id = identity.get('user_id') if isinstance(identity, dict) else identity
            user_role = identity.get('role') if isinstance(identity, dict) else None
            
            if not user_role and user_id:
                user = User.query.get(user_id)
                if user:
                    user_role = user.role
            
            if user_role not in allowed_roles:
                return jsonify({
                    'status': 'error',
                    'message': f'Access Forbidden: Requires one of roles {allowed_roles}. Current role: {user_role}'
                }), 403
                
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def admin_required():
    """Shortcut decorator requiring Admin role."""
    return role_required(['Admin'])

def auditor_required():
    """Shortcut decorator requiring Auditor role."""
    return role_required(['Admin', 'Auditor'])

def company_required():
    """Shortcut decorator requiring Company role or Admin."""
    return role_required(['Admin', 'Company'])
