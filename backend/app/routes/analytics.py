from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.services.analytics_service import AnalyticsService
from app.utils.errors import success_response, error_response

analytics_bp = Blueprint('analytics', __name__)

def _get_current_user_context():
    """Helper to extract authenticated user identity, role, and company context."""
    raw_identity = get_jwt_identity()
    if isinstance(raw_identity, dict):
        user_id = int(raw_identity.get('user_id', 0))
    else:
        user_id = int(raw_identity)

    user = db.session.get(User, user_id)
    if not user:
        return None, 'Company', None, None

    return user.id, user.role, user.company_id, user


@analytics_bp.route('/company/dashboard', methods=['GET'])
@jwt_required()
def get_company_dashboard_analytics():
    """
    GET /api/v1/analytics/company/dashboard
    Returns summary metrics, risk distribution, anomaly metrics, and compliance summary for company dashboard.
    """
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        
        target_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        summary = AnalyticsService.get_company_dashboard_summary(target_company_id, date_range)
        risk_dist = AnalyticsService.get_risk_distribution(target_company_id, date_range)
        anomalies = AnalyticsService.get_anomaly_summary(target_company_id, date_range)
        processing = AnalyticsService.get_document_processing_stats(target_company_id, date_range)

        return success_response(
            data={
                "summary": summary,
                "risk_distribution": risk_dist,
                "anomalies": anomalies,
                "processing_stats": processing
            },
            message="Company dashboard analytics retrieved successfully."
        )
    except Exception as e:
        return error_response(message=f"Error retrieving company dashboard analytics: {str(e)}", status_code=500)


@analytics_bp.route('/company/risk', methods=['GET'])
@jwt_required()
def get_risk_analytics():
    """GET /api/v1/analytics/company/risk - Risk distribution & anomaly metrics."""
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        target_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        risk_dist = AnalyticsService.get_risk_distribution(target_company_id, date_range)
        anomalies = AnalyticsService.get_anomaly_summary(target_company_id, date_range)

        return success_response(
            data={"risk_distribution": risk_dist, "anomaly_summary": anomalies},
            message="Risk analytics retrieved."
        )
    except Exception as e:
        return error_response(message=f"Error retrieving risk analytics: {str(e)}", status_code=500)


@analytics_bp.route('/company/compliance', methods=['GET'])
@jwt_required()
def get_compliance_analytics():
    """GET /api/v1/analytics/company/compliance - Compliance deadlines & status ratios."""
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        target_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        data = AnalyticsService.get_compliance_analytics(target_company_id, date_range)
        return success_response(data=data, message="Compliance analytics retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving compliance analytics: {str(e)}", status_code=500)


@analytics_bp.route('/company/blockchain', methods=['GET'])
@jwt_required()
def get_blockchain_analytics():
    """GET /api/v1/analytics/company/blockchain - Blockchain document integrity stats."""
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        target_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        data = AnalyticsService.get_blockchain_analytics(target_company_id, date_range)
        return success_response(data=data, message="Blockchain analytics retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving blockchain analytics: {str(e)}", status_code=500)


@analytics_bp.route('/company/audit-reports', methods=['GET'])
@jwt_required()
def get_audit_reports_analytics():
    """GET /api/v1/analytics/company/audit-reports - Audit report analytics & recent list."""
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        target_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        data = AnalyticsService.get_audit_report_analytics(target_company_id, date_range)
        return success_response(data=data, message="Audit report analytics retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving audit report analytics: {str(e)}", status_code=500)


@analytics_bp.route('/auditor/dashboard', methods=['GET'])
@jwt_required()
def get_auditor_dashboard_analytics():
    """
    GET /api/v1/analytics/auditor/dashboard
    Returns auditor portal dashboard summary and priority review document list.
    """
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')

        summary = AnalyticsService.get_auditor_dashboard_summary(user_id, date_range)
        priority_docs = AnalyticsService.get_auditor_priority_documents(user_id, limit=10, date_range=date_range)

        return success_response(
            data={
                "summary": summary,
                "priority_documents": priority_docs
            },
            message="Auditor dashboard analytics retrieved."
        )
    except Exception as e:
        return error_response(message=f"Error retrieving auditor dashboard analytics: {str(e)}", status_code=500)


@analytics_bp.route('/auditor/priority', methods=['GET'])
@jwt_required()
def get_auditor_priority_queue():
    """GET /api/v1/analytics/auditor/priority - Retrieves priority review documents list."""
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        limit = request.args.get('limit', type=int, default=15)

        priority_docs = AnalyticsService.get_auditor_priority_documents(user_id, limit=limit, date_range=date_range)
        return success_response(data=priority_docs, message="Auditor priority queue retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving priority queue: {str(e)}", status_code=500)


@analytics_bp.route('/documents', methods=['GET'])
@jwt_required()
def get_document_analytics():
    """GET /api/v1/analytics/documents - Filtered document analytics search."""
    try:
        user_id, user_role, user_company_id, user = _get_current_user_context()
        date_range = request.args.get('date_range', 'all')
        target_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        stats = AnalyticsService.get_document_processing_stats(target_company_id, date_range)
        return success_response(data=stats, message="Document processing analytics retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving document analytics: {str(e)}", status_code=500)
