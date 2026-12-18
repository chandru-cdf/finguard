from datetime import datetime, timezone
from app import db

class ComplianceSchedule(db.Model):
    """
    ComplianceSchedule Model managing document submission deadlines,
    reminder dates, penalty configurations, and submission statuses.
    """
    __tablename__ = 'compliance_schedules'

    id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), primary_key=True, autoincrement=True)
    company_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    submission_type = db.Column(
        db.Enum('Tax Return', 'Quarterly Financials', 'Insurance Claim', 'Annual Audit', name='submission_type_enum'),
        default='Quarterly Financials',
        nullable=False,
        index=True
    )
    deadline = db.Column(db.DateTime, nullable=False, index=True)
    reminder_date = db.Column(db.DateTime, nullable=False, index=True)
    status = db.Column(
        db.Enum('Pending', 'Reminder Sent', 'Completed', 'Overdue', 'Late Submission', name='compliance_status_enum'),
        default='Pending',
        nullable=False,
        index=True
    )
    penalty_amount = db.Column(db.Numeric(15, 2), default=0.00, nullable=False)
    penalty_type = db.Column(
        db.Enum('None', 'Fixed', 'Per Day', name='penalty_type_enum'),
        default='None',
        nullable=False
    )
    document_id = db.Column(db.BigInteger().with_variant(db.Integer, 'sqlite'), db.ForeignKey('documents.id', ondelete='SET NULL'), nullable=True, index=True)
    submitted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    company = db.relationship('Company', back_populates='compliance_schedules')
    document = db.relationship('Document', lazy='select')
    notifications = db.relationship('Notification', back_populates='compliance_schedule', lazy='select', cascade='all, delete-orphan')

    def __init__(
        self,
        company_id=None,
        title=None,
        description=None,
        submission_type='Quarterly Financials',
        deadline=None,
        reminder_date=None,
        status='Pending',
        penalty_amount=0.00,
        penalty_type='None',
        document_id=None,
        submitted_at=None,
        **kwargs
    ):
        """Initialize ComplianceSchedule instance with attributes."""
        kwargs.update({
            'company_id': company_id,
            'title': title,
            'description': description,
            'submission_type': submission_type,
            'deadline': deadline,
            'reminder_date': reminder_date,
            'status': status,
            'penalty_amount': penalty_amount,
            'penalty_type': penalty_type,
            'document_id': document_id,
            'submitted_at': submitted_at
        })
        super().__init__(**kwargs)


    def to_dict(self):
        """Serialize ComplianceSchedule model to JSON dictionary."""
        now_utc = datetime.now(timezone.utc)
        deadline_utc = self.deadline.replace(tzinfo=timezone.utc) if self.deadline and self.deadline.tzinfo is None else self.deadline
        
        days_remaining = 0
        days_overdue = 0
        if deadline_utc:
            diff_days = (deadline_utc - now_utc).days
            if diff_days >= 0:
                days_remaining = diff_days
            else:
                days_overdue = abs(diff_days)

        # Calculate system penalty if overdue/late
        calculated_penalty = float(self.penalty_amount or 0.0)
        if self.penalty_type == 'Per Day' and (days_overdue > 0 or self.status in ['Overdue', 'Late Submission']):
            eff_late_days = days_overdue
            if self.submitted_at and self.deadline:
                sub_utc = self.submitted_at.replace(tzinfo=timezone.utc) if self.submitted_at.tzinfo is None else self.submitted_at
                eff_late_days = max(0, (sub_utc - deadline_utc).days)
            calculated_penalty = float(self.penalty_amount or 0.0) * eff_late_days

        return {
            'id': self.id,
            'company_id': self.company_id,
            'company_name': self.company.company_name if self.company else None,
            'title': self.title,
            'description': self.description,
            'submission_type': self.submission_type,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'reminder_date': self.reminder_date.isoformat() if self.reminder_date else None,
            'status': self.status,
            'penalty_amount': float(self.penalty_amount or 0.0),
            'penalty_type': self.penalty_type,
            'calculated_penalty': calculated_penalty,
            'penalty_disclaimer': 'System-configured penalty (not verified government fine)',
            'document_id': self.document_id,
            'document_name': self.document.original_filename if self.document else None,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
            'days_remaining': days_remaining,
            'days_overdue': days_overdue,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<ComplianceSchedule '{self.title}' Status: {self.status}>"
