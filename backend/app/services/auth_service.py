from flask_jwt_extended import create_access_token
from app import db
from app.models.user import User
from app.models.company import Company
from app.utils.validators import validate_email, validate_password, validate_phone_number
from app.utils.security import hash_password, check_password
from app.utils.errors import APIError

class AuthService:
    """Business service layer for authentication and user management."""

    @staticmethod
    def register_user(data: dict) -> dict:
        """Registers a new platform user with validation and bcrypt hashing."""
        email = data.get('email', '').strip()
        password = data.get('password', '')
        full_name = data.get('full_name', '').strip()
        phone_number = data.get('phone_number', '').strip()
        role = data.get('role', 'Company').strip()
        company_id = data.get('company_id')

        # Validation
        is_valid_email, email_err = validate_email(email)
        if not is_valid_email:
            raise APIError(email_err, status_code=400, errors={'email': email_err})

        is_valid_pw, pw_err = validate_password(password)
        if not is_valid_pw:
            raise APIError(pw_err, status_code=400, errors={'password': pw_err})

        is_valid_phone, phone_err = validate_phone_number(phone_number)
        if not is_valid_phone:
            raise APIError(phone_err, status_code=400, errors={'phone_number': phone_err})

        if not full_name:
            raise APIError("Full Name is required.", status_code=400, errors={'full_name': "Full Name is required."})

        if role not in ['Admin', 'Company', 'Auditor']:
            raise APIError("Invalid role. Allowed roles: Admin, Company, Auditor.", status_code=400)

        # Duplicate Email Check
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            raise APIError("Email address is already registered.", status_code=409, errors={'email': "Duplicate email."})

        # Validate Company ID if provided
        if company_id:
            company = Company.query.get(company_id)
            if not company:
                raise APIError(f"Company ID {company_id} not found.", status_code=404)

        # Create user record
        pw_hash = hash_password(password)
        new_user = User(
            full_name=full_name,
            email=email,
            password_hash=pw_hash,
            phone_number=phone_number,
            role=role,
            company_id=company_id
        )

        db.session.add(new_user)
        db.session.commit()

        # Generate JWT Token
        claims = {
            'user_id': new_user.id,
            'email': new_user.email,
            'role': new_user.role,
            'company_id': new_user.company_id
        }
        access_token = create_access_token(
            identity=str(new_user.id),
            additional_claims=claims
        )

        return {
            'user': new_user.to_dict(),
            'access_token': access_token
        }

    @staticmethod
    def login_user(data: dict) -> dict:
        """Authenticates user credentials and returns JWT token."""
        email = data.get('email', '').strip()
        password = data.get('password', '')

        if not email or not password:
            raise APIError("Email and password are required.", status_code=400)

        user = User.query.filter_by(email=email).first()
        if not user or not check_password(password, user.password_hash):
            raise APIError("Invalid email or password.", status_code=401)

        if not user.is_active:
            raise APIError("User account is deactivated. Contact Administrator.", status_code=403)

        # Generate JWT Token
        claims = {
            'user_id': user.id,
            'email': user.email,
            'role': user.role,
            'company_id': user.company_id
        }
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims=claims
        )

        return {
            'user': user.to_dict(),
            'access_token': access_token
        }

