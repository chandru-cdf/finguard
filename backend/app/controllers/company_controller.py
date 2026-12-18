from flask import request
from app.services.company_service import CompanyService
from app.utils.errors import success_response, error_response, APIError

class CompanyController:
    """Controller for Company HTTP requests."""

    @staticmethod
    def get_companies():
        """GET /api/v1/companies"""
        try:
            companies = CompanyService.get_all_companies()
            return success_response(data=companies, message="Companies retrieved successfully.")
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    def get_company_by_id(company_id: int):
        """GET /api/v1/companies/<id>"""
        try:
            company = CompanyService.get_company_by_id(company_id)
            return success_response(data=company, message="Company profile retrieved successfully.")
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    def create_company():
        """POST /api/v1/companies"""
        data = request.get_json()
        if not data:
            return error_response("Missing JSON request body.", status_code=400)

        try:
            company = CompanyService.create_company(data)
            return success_response(
                data=company,
                message="Company registered successfully.",
                status_code=201
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code, errors=e.errors)
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)
