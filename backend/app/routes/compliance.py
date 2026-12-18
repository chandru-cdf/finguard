from datetime import datetime, timezone
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.services.reminder_service import ReminderService
from app.utils.errors import success_response, error_response, APIError

compliance_bp = Blueprint('compliance', __name__)

def _get_current_user_context():
    """Helper to extract current authenticated user and company ID from JWT identity."""
    raw_identity = get_jwt_identity()
    if isinstance(raw_identity, dict):
        user_id = int(raw_identity.get('user_id', 0))
    else:
        user_id = int(raw_identity)

    user = db.session.get(User, user_id)
    if not user:
        return None, 'Company', None

    return user.id, user.role, user.company_id


@compliance_bp.route('/schedules', methods=['POST'])
@jwt_required()
def create_schedule():
    """
    POST /api/v1/compliance/schedules
    Create a new compliance schedule with 7-day default reminder date.
    """
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        data = request.get_json() or {}
        company_id = data.get('company_id') or user_company_id

        if not company_id:
            return error_response("Company ID is required to create a compliance schedule.", status_code=400)

        title = data.get('title')
        description = data.get('description')
        submission_type = data.get('submission_type', 'Quarterly Financials')
        deadline_str = data.get('deadline')
        reminder_days = int(data.get('reminder_days', 7))
        penalty_amount = float(data.get('penalty_amount', 0.0))
        penalty_type = data.get('penalty_type', 'None')

        if not deadline_str:
            return error_response("Deadline date string is required.", status_code=400)

        deadline_dt = datetime.fromisoformat(deadline_str.replace('Z', '+00:00'))

        schedule = ReminderService.create_schedule(
            company_id=company_id,
            title=title,
            description=description,
            submission_type=submission_type,
            deadline=deadline_dt,
            reminder_days=reminder_days,
            penalty_amount=penalty_amount,
            penalty_type=penalty_type
        )
        return success_response(data=schedule, message="Compliance schedule created successfully.", status_code=201)
    except APIError as e:
        return error_response(message=e.message, status_code=e.status_code)
    except Exception as e:
        return error_response(message=f"Error creating compliance schedule: {str(e)}", status_code=500)


@compliance_bp.route('/schedules', methods=['GET'])
@jwt_required()
def get_schedules():
    """
    GET /api/v1/compliance/schedules
    Retrieve compliance schedules filtered by user role and company.
    """
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        status_filter = request.args.get('status')
        type_filter = request.args.get('submission_type')

        filter_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        schedules = ReminderService.get_schedules(
            company_id=filter_company_id,
            status=status_filter,
            submission_type=type_filter
        )
        return success_response(data=schedules, message="Compliance schedules retrieved successfully.")
    except Exception as e:
        return error_response(message=f"Error retrieving compliance schedules: {str(e)}", status_code=500)


@compliance_bp.route('/schedules/upcoming', methods=['GET'])
@jwt_required()
def get_upcoming_schedules():
    """GET /api/v1/compliance/schedules/upcoming - Retrieve upcoming deadlines."""
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        filter_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        schedules = ReminderService.get_upcoming_schedules(company_id=filter_company_id)
        return success_response(data=schedules, message="Upcoming compliance schedules retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving upcoming schedules: {str(e)}", status_code=500)


@compliance_bp.route('/schedules/overdue', methods=['GET'])
@jwt_required()
def get_overdue_schedules():
    """GET /api/v1/compliance/schedules/overdue - Retrieve overdue deadlines."""
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        filter_company_id = user_company_id if user_role == 'Company' else request.args.get('company_id', type=int)

        schedules = ReminderService.get_overdue_schedules(company_id=filter_company_id)
        return success_response(data=schedules, message="Overdue compliance schedules retrieved.")
    except Exception as e:
        return error_response(message=f"Error retrieving overdue schedules: {str(e)}", status_code=500)


@compliance_bp.route('/schedules/<int:schedule_id>', methods=['GET'])
@jwt_required()
def get_schedule_by_id(schedule_id: int):
    """GET /api/v1/compliance/schedules/<id> - Get single schedule details."""
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        schedule = ReminderService.get_schedule_by_id(schedule_id)

        if user_role == 'Company' and user_company_id and schedule.get('company_id') != user_company_id:
            return error_response("Forbidden: Cannot view compliance data of another company.", status_code=403)

        return success_response(data=schedule, message="Compliance schedule details retrieved.")
    except APIError as e:
        return error_response(message=e.message, status_code=e.status_code)
    except Exception as e:
        return error_response(message=f"Error fetching schedule: {str(e)}", status_code=500)


@compliance_bp.route('/schedules/<int:schedule_id>', methods=['PUT'])
@jwt_required()
def update_schedule(schedule_id: int):
    """PUT /api/v1/compliance/schedules/<id> - Update schedule."""
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        schedule = ReminderService.get_schedule_by_id(schedule_id)

        if user_role == 'Company' and user_company_id and schedule.get('company_id') != user_company_id:
            return error_response("Forbidden: Cannot modify compliance data of another company.", status_code=403)

        data = request.get_json() or {}
        updated_schedule = ReminderService.update_schedule(schedule_id, data)
        return success_response(data=updated_schedule, message="Compliance schedule updated successfully.")
    except APIError as e:
        return error_response(message=e.message, status_code=e.status_code)
    except Exception as e:
        return error_response(message=f"Error updating schedule: {str(e)}", status_code=500)


@compliance_bp.route('/schedules/<int:schedule_id>/submit', methods=['POST'])
@jwt_required()
def submit_schedule_document(schedule_id: int):
    """
    POST /api/v1/compliance/schedules/<id>/submit
    Link an uploaded document to compliance schedule and update submission status.
    """
    try:
        user_id, user_role, user_company_id = _get_current_user_context()
        schedule = ReminderService.get_schedule_by_id(schedule_id)

        if user_role == 'Company' and user_company_id and schedule.get('company_id') != user_company_id:
            return error_response("Forbidden: Cannot submit document for another company's schedule.", status_code=403)

        data = request.get_json() or {}
        document_id = data.get('document_id')

        if not document_id:
            return error_response("document_id is required for submission.", status_code=400)

        result = ReminderService.submit_schedule_document(schedule_id, document_id, user_id)
        return success_response(data=result, message="Document submitted for compliance schedule successfully.")
    except APIError as e:
        return error_response(message=e.message, status_code=e.status_code)
    except Exception as e:
        return error_response(message=f"Error submitting schedule document: {str(e)}", status_code=500)


@compliance_bp.route('/check-reminders', methods=['POST'])
@jwt_required()
def check_reminders_trigger():
    """POST /api/v1/compliance/check-reminders - Manually trigger automated reminder & overdue check."""
    try:
        res = ReminderService.check_and_process_reminders()
        return success_response(data=res, message="Automated reminder & overdue check executed successfully.")
    except Exception as e:
        return error_response(message=f"Error executing reminder check: {str(e)}", status_code=500)
