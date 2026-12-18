from datetime import datetime, timedelta, timezone
from app import db
from app.models.compliance_schedule import ComplianceSchedule
from app.models.document import Document
from app.models.user import User
from app.models.notification import Notification
from app.services.notification_service import NotificationService
from app.utils.errors import APIError

class ReminderService:
    """
    Dedicated Reminder & Compliance Schedule Service for FinGuard.
    Handles schedule creation, 7-day automated reminders, overdue detection,
    document submission linking, and system penalty calculations.
    """

    @staticmethod
    def create_schedule(
        company_id: int,
        title: str,
        description: str = None,
        submission_type: str = 'Quarterly Financials',
        deadline: datetime = None,
        reminder_days: int = 7,
        penalty_amount: float = 0.0,
        penalty_type: str = 'None'
    ):
        """Create a new compliance schedule with 7-day default reminder date."""
        if not company_id:
            raise APIError("Company ID is required to create a compliance schedule.", status_code=400)
        if not title:
            raise APIError("Schedule title is required.", status_code=400)
        if not deadline:
            raise APIError("Schedule deadline date is required.", status_code=400)

        # Make deadline timezone-aware UTC
        if deadline.tzinfo is None:
            deadline_utc = deadline.replace(tzinfo=timezone.utc)
        else:
            deadline_utc = deadline.astimezone(timezone.utc)

        # Calculate reminder date (default 7 days before deadline)
        reminder_date_utc = deadline_utc - timedelta(days=max(1, reminder_days))

        schedule = ComplianceSchedule(
            company_id=company_id,
            title=title,
            description=description,
            submission_type=submission_type,
            deadline=deadline_utc,
            reminder_date=reminder_date_utc,
            status='Pending',
            penalty_amount=penalty_amount,
            penalty_type=penalty_type
        )
        db.session.add(schedule)
        db.session.commit()

        return schedule.to_dict()

    @staticmethod
    def get_schedules(company_id: int = None, status: str = None, submission_type: str = None):
        """Retrieve compliance schedules filtered by company or status."""
        query = ComplianceSchedule.query

        if company_id:
            query = query.filter_by(company_id=company_id)
        if status:
            query = query.filter_by(status=status)
        if submission_type:
            query = query.filter_by(submission_type=submission_type)

        schedules = query.order_by(ComplianceSchedule.deadline.asc()).all()
        return [s.to_dict() for s in schedules]

    @staticmethod
    def get_schedule_by_id(schedule_id: int):
        """Retrieve single compliance schedule details."""
        schedule = db.session.get(ComplianceSchedule, schedule_id)
        if not schedule:
            raise APIError(f"Compliance schedule ID {schedule_id} not found.", status_code=404)
        return schedule.to_dict()

    @staticmethod
    def get_upcoming_schedules(company_id: int = None):
        """Retrieve upcoming compliance schedules where deadline is in the future."""
        now_utc = datetime.now(timezone.utc)
        query = ComplianceSchedule.query.filter(ComplianceSchedule.status.in_(['Pending', 'Reminder Sent']))
        if company_id:
            query = query.filter_by(company_id=company_id)
        
        schedules = query.filter(ComplianceSchedule.deadline >= now_utc).order_by(ComplianceSchedule.deadline.asc()).all()
        return [s.to_dict() for s in schedules]

    @staticmethod
    def get_overdue_schedules(company_id: int = None):
        """Retrieve overdue compliance schedules where deadline has passed without completion."""
        now_utc = datetime.now(timezone.utc)
        query = ComplianceSchedule.query
        if company_id:
            query = query.filter_by(company_id=company_id)
        
        schedules = query.filter(
            (ComplianceSchedule.status == 'Overdue') |
            ((ComplianceSchedule.deadline < now_utc) & (ComplianceSchedule.status.in_(['Pending', 'Reminder Sent'])))
        ).order_by(ComplianceSchedule.deadline.asc()).all()

        return [s.to_dict() for s in schedules]

    @staticmethod
    def update_schedule(schedule_id: int, data: dict):
        """Update existing compliance schedule metadata."""
        schedule = db.session.get(ComplianceSchedule, schedule_id)
        if not schedule:
            raise APIError(f"Compliance schedule ID {schedule_id} not found.", status_code=404)

        if 'title' in data and data['title']:
            schedule.title = data['title']
        if 'description' in data:
            schedule.description = data['description']
        if 'submission_type' in data and data['submission_type']:
            schedule.submission_type = data['submission_type']
        if 'penalty_amount' in data:
            schedule.penalty_amount = float(data['penalty_amount'] or 0.0)
        if 'penalty_type' in data and data['penalty_type']:
            schedule.penalty_type = data['penalty_type']

        if 'deadline' in data and data['deadline']:
            d = datetime.fromisoformat(data['deadline'].replace('Z', '+00:00'))
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            schedule.deadline = d
            reminder_days = int(data.get('reminder_days', 7))
            schedule.reminder_date = d - timedelta(days=reminder_days)

        db.session.commit()
        return schedule.to_dict()

    @classmethod
    def check_and_process_reminders(cls):
        """
        Background Job / Scheduled Function:
        1. Find schedules reaching reminder date (default 7 days prior).
        2. Generate and send reminder notifications to company users (preventing duplicates).
        3. Identify passed deadlines with pending status and mark as OVERDUE with warning alerts.
        """
        now_utc = datetime.now(timezone.utc)
        reminders_sent = 0
        overdue_marked = 0

        # Step A: Process Upcoming Reminders (7 Days Before Deadline)
        upcoming_schedules = ComplianceSchedule.query.filter(
            ComplianceSchedule.status == 'Pending',
            ComplianceSchedule.reminder_date <= now_utc,
            ComplianceSchedule.deadline > now_utc
        ).all()

        for sched in upcoming_schedules:
            # Check if reminder notification already sent for this schedule
            existing_notif = Notification.query.filter_by(
                related_schedule_id=sched.id,
                type='Reminder'
            ).first()

            if not existing_notif:
                sched.status = 'Reminder Sent'
                company_users = User.query.filter_by(company_id=sched.company_id).all()
                deadline_str = sched.deadline.strftime("%d %b %Y")
                title = f"🔔 Compliance Reminder: {sched.title}"
                message = f"Your required {sched.submission_type} is due on {deadline_str}. Please submit required documents."

                for user in company_users:
                    NotificationService.create_notification(
                        user_id=user.id,
                        company_id=sched.company_id,
                        title=title,
                        message=message,
                        type='Reminder',
                        related_schedule_id=sched.id
                    )
                reminders_sent += 1

        # Step B: Process Overdue Deadlines
        overdue_schedules = ComplianceSchedule.query.filter(
            ComplianceSchedule.status.in_(['Pending', 'Reminder Sent']),
            ComplianceSchedule.deadline < now_utc
        ).all()

        for sched in overdue_schedules:
            sched.status = 'Overdue'
            company_users = User.query.filter_by(company_id=sched.company_id).all()
            deadline_str = sched.deadline.strftime("%d %b %Y")
            title = f"⚠ Compliance Submission Overdue: {sched.title}"
            message = f"The submission deadline ({deadline_str}) has passed without required document submission."

            for user in company_users:
                NotificationService.create_notification(
                    user_id=user.id,
                    company_id=sched.company_id,
                    title=title,
                    message=message,
                    type='Overdue',
                    related_schedule_id=sched.id
                )
            overdue_marked += 1

        db.session.commit()
        return {
            "status": "success",
            "reminders_sent": reminders_sent,
            "overdue_marked": overdue_marked,
            "processed_at": now_utc.isoformat()
        }

    @staticmethod
    def submit_schedule_document(schedule_id: int, document_id: int, user_id: int):
        """Link uploaded document to compliance schedule and update submission status."""
        schedule = db.session.get(ComplianceSchedule, schedule_id)
        if not schedule:
            raise APIError(f"Compliance schedule ID {schedule_id} not found.", status_code=404)

        document = db.session.get(Document, document_id)
        if not document:
            raise APIError(f"Uploaded Document ID {document_id} not found.", status_code=404)

        now_utc = datetime.now(timezone.utc)
        deadline_utc = schedule.deadline.replace(tzinfo=timezone.utc) if schedule.deadline.tzinfo is None else schedule.deadline

        schedule.document_id = document_id
        schedule.submitted_at = now_utc

        if now_utc <= deadline_utc:
            schedule.status = 'Completed'
            status_text = "Completed"
            notif_type = "Success"
            title = f"✓ Submission Completed: {schedule.title}"
            message = f"Required document '{document.original_filename}' submitted successfully before deadline."
        else:
            schedule.status = 'Late Submission'
            status_text = "Late Submission"
            notif_type = "Warning"
            late_days = (now_utc - deadline_utc).days
            title = f"⚠ Late Submission Received: {schedule.title}"
            message = f"Document '{document.original_filename}' submitted {late_days} day(s) after deadline."

        db.session.commit()

        # Send confirmation notification
        user = db.session.get(User, user_id)
        company_id = schedule.company_id
        company_users = User.query.filter_by(company_id=company_id).all() if company_id else [user]
        
        for u in company_users:
            NotificationService.create_notification(
                user_id=u.id,
                company_id=company_id,
                title=title,
                message=message,
                type=notif_type,
                related_schedule_id=schedule.id
            )

        return schedule.to_dict()
