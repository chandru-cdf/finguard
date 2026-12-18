from flask import request
from flask_jwt_extended import get_jwt_identity, get_jwt, jwt_required
from app.services.document_service import DocumentService
from app.utils.errors import success_response, error_response, APIError

class DocumentController:
    """Controller for Document HTTP requests."""

    @staticmethod
    def upload_document():
        """POST /api/v1/documents/upload"""
        if 'file' not in request.files:
            return error_response("No 'file' field in multipart request.", status_code=400)

        file = request.files['file']
        company_id = request.form.get('company_id')
        document_category = request.form.get('document_category') or request.form.get('category') or 'Financial Statements'
        title = request.form.get('title')
        description = request.form.get('description')

        claims = get_jwt() or {}
        identity = get_jwt_identity()
        user_id = claims.get('user_id') or identity
        user_company_id = claims.get('company_id')

        # Fallback to JWT user's company_id or default company 1 if not passed in form
        target_company_id = company_id or user_company_id or 1

        try:
            doc = DocumentService.upload_document(
                file=file,
                company_id=int(target_company_id),
                user_id=int(user_id) if user_id else 1,
                document_category=document_category,
                title=title,
                description=description
            )
            return success_response(
                data=doc,
                message="Document uploaded and SHA-256 hash generated successfully.",
                status_code=201
            )
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code, errors=e.errors)
        except Exception as e:
            return error_response(message=f"Internal Server Error during upload: {str(e)}", status_code=500)

    @staticmethod
    def get_documents():
        """GET /api/v1/documents"""
        company_id = request.args.get('company_id')
        status = request.args.get('status')
        category = request.args.get('category') or request.args.get('document_category')
        search = request.args.get('search') or request.args.get('q')
        file_type = request.args.get('file_type')
        page = request.args.get('page')
        limit = request.args.get('limit')

        claims = get_jwt() or {}
        user_role = claims.get('role')
        user_company_id = claims.get('company_id')

        # Scope company users to their own company
        if user_role == 'Company' and user_company_id:
            company_id = user_company_id

        try:
            docs = DocumentService.get_documents(
                company_id=int(company_id) if company_id else None,
                status=status,
                category=category,
                search=search,
                file_type=file_type,
                page=page,
                limit=limit
            )
            return success_response(data=docs, message="Documents retrieved successfully.")
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    def get_document_by_id(doc_id: int):
        """GET /api/v1/documents/<id>"""
        try:
            doc = DocumentService.get_document_by_id(doc_id)
            return success_response(data=doc, message="Document retrieved successfully.")
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Internal Server Error: {str(e)}", status_code=500)

    @staticmethod
    def preview_document(doc_id: int):
        """GET /api/v1/documents/<id>/file"""
        try:
            return DocumentService.get_document_file(doc_id)
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Error serving file: {str(e)}", status_code=500)

    @staticmethod
    def delete_document(doc_id: int):
        """DELETE /api/v1/documents/<id>"""
        try:
            DocumentService.delete_document(doc_id)
            return success_response(message="Document deleted successfully.")
        except APIError as e:
            return error_response(message=e.message, status_code=e.status_code)
        except Exception as e:
            return error_response(message=f"Internal Server Error during deletion: {str(e)}", status_code=500)
