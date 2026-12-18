import os
from flask import Blueprint, request, send_file, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.document import Document
from app.models.audit_report import AuditReport
from app.services.report_service import ReportService
from app.utils.errors import success_response, error_response, APIError

reports_bp = Blueprint('reports', __name__)

def _get_current_user_context():
    """Helper to extract current authenticated user and company ID from JWT identity."""
    raw_identity = get_jwt_identity()
    if isinstance(raw_identity, dict):
        user_id = int(raw_identity.get('user_id', 0))
    else:
        user_id = int(raw_identity)

    user = db.session.get(User, user_id)
    if not user:
        return None, 'Company', None, None

    return user.id, user.role, user.company_id, user


@reports_bp.route('/status', methods=['GET'])
@reports_bp.route('/reports/status', methods=['GET'])
@reports_bp.route('/audit-reports/status', methods=['GET'])
def reports_status():
    """Endpoint for Audit Report Generation service status."""
    return jsonify({
        "module": "Audit Report Generation Service",
        "status": "Active (Phase 9 Complete)"
    }), 200


@reports_bp.route('/audit-reports/generate/<int:document_id>', methods=['POST'])
@reports_bp.route('/reports/generate/<int:document_id>', methods=['POST'])
@jwt_required()
def generate_audit_report(document_id: int):
    """
    POST /api/v1/audit-reports/generate/<document_id>
    Generates a structured PDF audit report for the specified document.
    """
    try:
        user_id, user_role, user_company_id, current_user = _get_current_user_context()
        document = Document.query.get(document_id)
        if not document:
            return error_response(f"Document #{document_id} not found.", status_code=404)

        # Multi-tenant Authorization Check
        if user_role == 'Company' and user_company_id and document.company_id != user_company_id:
            return error_response("Forbidden: Cannot generate audit report for another company's document.", status_code=403)

        report = ReportService.generate_audit_report(document_id=document_id, auditor_id=user_id)
        return success_response(
            data=report.to_dict(),
            message="Audit report generated successfully.",
            status_code=201
        )
    except ValueError as e:
        return error_response(message=str(e), status_code=404)
    except Exception as e:
        return error_response(message=f"Error generating audit report: {str(e)}", status_code=500)


@reports_bp.route('/audit-reports', methods=['GET'])
@reports_bp.route('/reports', methods=['GET'])
@jwt_required()
def list_audit_reports():
    """
    GET /api/v1/audit-reports
    Lists audit reports accessible to the authenticated user with optional pagination.
    """
    try:
        user_id, user_role, user_company_id, current_user = _get_current_user_context()
        
        query = AuditReport.query
        if user_role == 'Company' and user_company_id:
            # Filter reports by company documents or direct company_id
            query = query.join(Document, AuditReport.document_id == Document.id)\
                         .filter((Document.company_id == user_company_id) | (AuditReport.company_id == user_company_id))
        
        # Optional document_id filter
        doc_id = request.args.get('document_id', type=int)
        if doc_id:
            query = query.filter(AuditReport.document_id == doc_id)

        query = query.order_by(AuditReport.created_at.desc())

        # Support optional pagination
        page = request.args.get('page', type=int)
        limit = request.args.get('limit', default=20, type=int)

        if page is not None:
            page = max(1, page)
            limit = max(1, min(100, limit))
            total = query.count()
            offset = (page - 1) * limit
            reports = query.offset(offset).limit(limit).all()
            total_pages = (total + limit - 1) // limit if limit > 0 else 1
            return success_response(
                data={
                    "page": page,
                    "limit": limit,
                    "total": total,
                    "total_pages": total_pages,
                    "data": [r.to_dict() for r in reports]
                },
                message=f"Retrieved {len(reports)} audit report(s)."
            )

        reports = query.all()
        return success_response(
            data=[r.to_dict() for r in reports],
            message=f"Retrieved {len(reports)} audit report(s)."
        )
    except Exception as e:
        return error_response(message=f"Error listing audit reports: {str(e)}", status_code=500)


@reports_bp.route('/audit-reports/<int:report_id>', methods=['GET'])
@reports_bp.route('/reports/<int:report_id>', methods=['GET'])
@jwt_required()
def get_audit_report_details(report_id: int):
    """
    GET /api/v1/audit-reports/<report_id>
    Retrieve metadata and details for a specific audit report.
    """
    try:
        user_id, user_role, user_company_id, current_user = _get_current_user_context()
        report = AuditReport.query.get(report_id)
        if not report:
            return error_response(f"Audit report #{report_id} not found.", status_code=404)

        document = report.document
        if user_role == 'Company' and user_company_id and document and document.company_id != user_company_id:
            return error_response("Forbidden: Cannot access audit report belonging to another company.", status_code=403)

        return success_response(data=report.to_dict(), message="Audit report details retrieved.")
    except Exception as e:
        return error_response(message=f"Error fetching audit report details: {str(e)}", status_code=500)


@reports_bp.route('/audit-reports/<int:report_id>/download', methods=['GET'])
@reports_bp.route('/reports/<int:report_id>/download', methods=['GET'])
@jwt_required()
def download_audit_report_pdf(report_id: int):
    """
    GET /api/v1/audit-reports/<report_id>/download
    Download the generated PDF report file.
    """
    try:
        user_id, user_role, user_company_id, current_user = _get_current_user_context()
        report = AuditReport.query.get(report_id)
        if not report:
            return error_response(f"Audit report #{report_id} not found.", status_code=404)

        document = report.document
        if user_role == 'Company' and user_company_id and document and document.company_id != user_company_id:
            return error_response("Forbidden: Cannot download report of another company.", status_code=403)

        pdf_path = report.report_file_path
        if not pdf_path or not os.path.exists(pdf_path):
            # Regenerate if file missing
            try:
                report = ReportService.generate_audit_report(document_id=report.document_id, auditor_id=user_id)
                pdf_path = report.report_file_path
            except Exception as gen_err:
                return error_response(f"Report PDF file not found and could not be regenerated: {str(gen_err)}", status_code=404)

        filename = os.path.basename(pdf_path)
        return send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return error_response(message=f"Error downloading audit report: {str(e)}", status_code=500)


@reports_bp.route('/documents/<int:document_id>/audit-report', methods=['GET'])
@jwt_required()
def get_document_latest_audit_report(document_id: int):
    """
    GET /api/v1/documents/<document_id>/audit-report
    Retrieve the latest audit report associated with a document.
    """
    try:
        user_id, user_role, user_company_id, current_user = _get_current_user_context()
        document = Document.query.get(document_id)
        if not document:
            return error_response(f"Document #{document_id} not found.", status_code=404)

        if user_role == 'Company' and user_company_id and document.company_id != user_company_id:
            return error_response("Forbidden: Cannot view audit report for another company's document.", status_code=403)

        report = AuditReport.query.filter_by(document_id=document_id).order_by(AuditReport.created_at.desc()).first()
        if not report:
            return error_response("No audit report generated for this document yet.", status_code=404)

        return success_response(data=report.to_dict(), message="Latest document audit report retrieved.")
    except Exception as e:
        return error_response(message=f"Error fetching document audit report: {str(e)}", status_code=500)
