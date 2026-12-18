from app import db
from app.models.company import Company
from app.utils.validators import validate_company_name, validate_gst_number, validate_email, validate_phone_number
from app.utils.errors import APIError

class CompanyService:
    """Business service layer for Company management."""

    @staticmethod
    def get_all_companies():
        """Returns list of all registered active companies."""
        companies = Company.query.order_by(Company.created_at.desc()).all()
        return [comp.to_dict() for comp in companies]

    @staticmethod
    def get_company_by_id(company_id: int):
        """Retrieves single company by ID."""
        company = Company.query.get(company_id)
        if not company:
            raise APIError(f"Company ID {company_id} not found.", status_code=404)
        return company.to_dict()

    @staticmethod
    def create_company(data: dict):
        """Registers a new company with GST and email validation."""
        company_name = data.get('company_name', '').strip()
        gst_number = data.get('gst_number', '').strip().upper()
        email = data.get('email', '').strip()
        phone_number = data.get('phone_number', '').strip()
        address = data.get('address', '').strip()

        # Validation
        is_valid_name, name_err = validate_company_name(company_name)
        if not is_valid_name:
            raise APIError(name_err, status_code=400, errors={'company_name': name_err})

        is_valid_gst, gst_err = validate_gst_number(gst_number)
        if not is_valid_gst:
            raise APIError(gst_err, status_code=400, errors={'gst_number': gst_err})

        is_valid_email, email_err = validate_email(email)
        if not is_valid_email:
            raise APIError(email_err, status_code=400, errors={'email': email_err})

        is_valid_phone, phone_err = validate_phone_number(phone_number)
        if not is_valid_phone:
            raise APIError(phone_err, status_code=400, errors={'phone_number': phone_err})

        # Duplicate Checks
        if Company.query.filter_by(gst_number=gst_number).first():
            raise APIError(f"Company with GST Number '{gst_number}' already exists.", status_code=409, errors={'gst_number': "Duplicate GST."})

        if Company.query.filter_by(email=email).first():
            raise APIError(f"Company with Email '{email}' already exists.", status_code=409, errors={'email': "Duplicate Email."})

        new_company = Company(
            company_name=company_name,
            gst_number=gst_number,
            email=email,
            phone_number=phone_number,
            address=address
        )

        db.session.add(new_company)
        db.session.commit()

        return new_company.to_dict()
