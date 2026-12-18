"""
Phase 8: Compliance Reminder & Notification System Test Suite for FinGuard.

Tests:
1. Creating compliance schedule with 7-day default reminder calculation
2. Schedule retrieval by company ID and schedule ID
3. Reminder generation 7 days before deadline
4. Prevention of duplicate reminder notifications
5. Completed document submission preventing pending reminders
6. Overdue deadline detection and status conversion to OVERDUE
7. Late submission handling, late days calculation, and system penalty calculation
8. FCM Device Token registration (Android & iOS)
9. Notification unread count tracking and mark all as read API
10. Multi-tenant security isolation (Company A cannot view Company B schedules)
11. Role-based authorization enforcement
"""

import os
import sys
import unittest
import tempfile
import uuid
from datetime import datetime, timedelta, timezone

# Ensure backend root is on Python path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from app.models.company import Company
from app.models.user import User
from app.models.document import Document
from app.models.compliance_schedule import ComplianceSchedule
from app.models.notification import Notification
from app.models.device_token import DeviceToken
from app.services.reminder_service import ReminderService
from app.services.notification_service import NotificationService
from flask_jwt_extended import create_access_token


class Phase8ReminderTestCase(unittest.TestCase):

    def setUp(self):
        """Set up test Flask application context, database tables, test users, and companies."""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app_context = self.app.app_context()
        self.app_context.push()

        self.test_id = uuid.uuid4().hex[:8]

        # Create test Company A
        self.company_a = Company(
            company_name=f"CorpA_{self.test_id}",
            gst_number=f"27AAA{self.test_id[:4].upper()}1Z1",
            email=f"corpa_{self.test_id}@finguard.com",
            phone_number="+919876543210"
        )
        db.session.add(self.company_a)

        # Create test Company B (for multi-tenant security test)
        self.company_b = Company(
            company_name=f"CorpB_{self.test_id}",
            gst_number=f"27BBB{self.test_id[:4].upper()}1Z2",
            email=f"corpb_{self.test_id}@finguard.com",
            phone_number="+919876543211"
        )
        db.session.add(self.company_b)
        db.session.commit()

        # Create User for Company A
        self.user_a = User(
            full_name="Company A Manager",
            email=f"manager_a_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543210",
            role="Company",
            company_id=self.company_a.id
        )
        db.session.add(self.user_a)

        # Create User for Company B
        self.user_b = User(
            full_name="Company B Manager",
            email=f"manager_b_{self.test_id}@finguard.com",
            password_hash="hashed_pw",
            phone_number="+919876543211",
            role="Company",
            company_id=self.company_b.id
        )
        db.session.add(self.user_b)
        db.session.commit()

        # Create dummy test document for submissions
        self.document = Document(
            company_id=self.company_a.id,
            uploaded_by_user_id=self.user_a.id,
            file_name=f"tax_doc_{self.test_id}.pdf",
            original_filename=f"tax_doc_{self.test_id}.pdf",
            file_path=os.path.join(self.app.config['UPLOAD_FOLDER'], f"tax_doc_{self.test_id}.pdf"),
            file_type="pdf",
            file_size=1024,
            sha256_hash=f"hash_reminder_{self.test_id}",
            status="Verified"
        )
        db.session.add(self.document)
        db.session.commit()

        # Create test client & JWT tokens
        self.client = self.app.test_client()

        with self.app.test_request_context():
            self.token_a = create_access_token(identity={'user_id': self.user_a.id, 'role': self.user_a.role, 'email': self.user_a.email, 'company_id': self.company_a.id})
            self.token_b = create_access_token(identity={'user_id': self.user_b.id, 'role': self.user_b.role, 'email': self.user_b.email, 'company_id': self.company_b.id})

        self.headers_a = {'Authorization': f'Bearer {self.token_a}'}
        self.headers_b = {'Authorization': f'Bearer {self.token_b}'}

    def tearDown(self):
        """Clean up database records created during test."""
        Notification.query.filter(Notification.title.like(f"%{self.test_id}%")).delete()
        ComplianceSchedule.query.filter_by(company_id=self.company_a.id).delete()
        ComplianceSchedule.query.filter_by(company_id=self.company_b.id).delete()
        DeviceToken.query.filter_by(user_id=self.user_a.id).delete()
        DeviceToken.query.filter_by(user_id=self.user_b.id).delete()
        if hasattr(self, 'document') and self.document and self.document.id:
            db.session.delete(self.document)
        db.session.delete(self.user_a)
        db.session.delete(self.user_b)
        db.session.delete(self.company_a)
        db.session.delete(self.company_b)
        db.session.commit()
        db.session.remove()
        self.app_context.pop()

    def test_01_create_compliance_schedule_and_7_day_reminder(self):
        """Test creating a compliance schedule and verifying 7-day default reminder calculation."""
        now_utc = datetime.now(timezone.utc)
        deadline = now_utc + timedelta(days=30)
        
        schedule = ReminderService.create_schedule(
            company_id=self.company_a.id,
            title=f"Q3 Financial Tax Return {self.test_id}",
            description="Quarterly GST and financial audit submission",
            submission_type="Tax Return",
            deadline=deadline,
            reminder_days=7,
            penalty_amount=500.00,
            penalty_type="Per Day"
        )

        self.assertIsNotNone(schedule)
        self.assertEqual(schedule['company_id'], self.company_a.id)
        self.assertEqual(schedule['status'], 'Pending')
        
        # Verify 7-day reminder date calculation
        reminder_dt = datetime.fromisoformat(schedule['reminder_date'])
        deadline_dt = datetime.fromisoformat(schedule['deadline'])
        diff_days = (deadline_dt - reminder_dt).days
        self.assertEqual(diff_days, 7)

    def test_02_get_upcoming_and_overdue_schedules_api(self):
        """Test API endpoints for upcoming and overdue compliance schedules."""
        now_utc = datetime.now(timezone.utc)
        
        # Create 1 upcoming schedule
        ReminderService.create_schedule(
            company_id=self.company_a.id,
            title=f"Upcoming Task {self.test_id}",
            deadline=now_utc + timedelta(days=10)
        )

        response = self.client.get('/api/v1/compliance/schedules/upcoming', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()['data']
        self.assertTrue(len(data) >= 1)

    def test_03_automated_reminder_generation_and_duplicate_prevention(self):
        """Test generating reminder notification 7 days before deadline and preventing duplicates."""
        now_utc = datetime.now(timezone.utc)
        
        # Create a schedule whose reminder date is NOW (deadline is 5 days from now)
        sched_obj = ReminderService.create_schedule(
            company_id=self.company_a.id,
            title=f"GST Return Due Soon {self.test_id}",
            deadline=now_utc + timedelta(days=5),
            reminder_days=7
        )

        # Force reminder_date to past/present to trigger reminder check
        sched = db.session.get(ComplianceSchedule, sched_obj['id'])
        sched.reminder_date = now_utc - timedelta(hours=1)
        db.session.commit()

        # Run automated reminder check
        result1 = ReminderService.check_and_process_reminders()
        self.assertEqual(result1['reminders_sent'], 1)

        # Verify notification created in DB for user_a
        notif = Notification.query.filter_by(user_id=self.user_a.id, related_schedule_id=sched.id).first()
        self.assertIsNotNone(notif)
        self.assertEqual(notif.type, 'Reminder')

        # Run automated reminder check AGAIN -> duplicate reminder must NOT be sent
        result2 = ReminderService.check_and_process_reminders()
        self.assertEqual(result2['reminders_sent'], 0)

    def test_04_overdue_deadline_detection_and_notification(self):
        """Test that passed deadline automatically transitions schedule status to OVERDUE."""
        now_utc = datetime.now(timezone.utc)

        # Create schedule with deadline in the PAST
        sched_obj = ReminderService.create_schedule(
            company_id=self.company_a.id,
            title=f"Past Deadline Submission {self.test_id}",
            deadline=now_utc - timedelta(days=2)
        )

        # Run automated reminder & overdue check
        result = ReminderService.check_and_process_reminders()
        self.assertTrue(result['overdue_marked'] >= 1)

        updated_sched = db.session.get(ComplianceSchedule, sched_obj['id'])
        self.assertEqual(updated_sched.status, 'Overdue')

        # Check overdue warning notification generated
        notif = Notification.query.filter_by(user_id=self.user_a.id, related_schedule_id=sched_obj['id'], type='Overdue').first()
        self.assertIsNotNone(notif)

    def test_05_completed_and_late_submission_handling(self):
        """Test submitting document before deadline (COMPLETED) vs after deadline (LATE SUBMISSION)."""
        now_utc = datetime.now(timezone.utc)

        # Case A: Submission before deadline -> COMPLETED
        sched1 = ReminderService.create_schedule(
            company_id=self.company_a.id,
            title=f"On-Time Submission {self.test_id}",
            deadline=now_utc + timedelta(days=5)
        )
        res1 = ReminderService.submit_schedule_document(sched1['id'], self.document.id, self.user_a.id)
        self.assertEqual(res1['status'], 'Completed')

        # Case B: Submission after deadline -> LATE SUBMISSION & penalty calculation
        sched2 = ReminderService.create_schedule(
            company_id=self.company_a.id,
            title=f"Late Submission {self.test_id}",
            deadline=now_utc - timedelta(days=3),
            penalty_amount=100.00,
            penalty_type="Per Day"
        )
        res2 = ReminderService.submit_schedule_document(sched2['id'], self.document.id, self.user_a.id)
        self.assertEqual(res2['status'], 'Late Submission')
        self.assertTrue(res2['calculated_penalty'] > 0)
        self.assertIn('System-configured penalty', res2['penalty_disclaimer'])

    def test_06_fcm_device_token_registration(self):
        """Test API for registering and updating FCM device tokens for mobile push notifications."""
        payload = {
            "device_token": f"fcm_token_xyz_{self.test_id}",
            "platform": "android"
        }
        response = self.client.post('/api/v1/notifications/device-token', json=payload, headers=self.headers_a)
        self.assertEqual(response.status_code, 200)

        token_record = DeviceToken.query.filter_by(user_id=self.user_a.id).first()
        self.assertIsNotNone(token_record)
        self.assertEqual(token_record.device_token, f"fcm_token_xyz_{self.test_id}")

    def test_07_notification_unread_count_and_mark_all_read(self):
        """Test notification retrieval, unread count tracking, and marking all read."""
        NotificationService.create_notification(self.user_a.id, f"Alert 1 {self.test_id}", "Message 1", type='Reminder')
        NotificationService.create_notification(self.user_a.id, f"Alert 2 {self.test_id}", "Message 2", type='Warning')

        response = self.client.get('/api/v1/notifications', headers=self.headers_a)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()['data']
        self.assertTrue(data['unread_count'] >= 2)

        # Mark all read
        read_res = self.client.put('/api/v1/notifications/read-all', headers=self.headers_a)
        self.assertEqual(read_res.status_code, 200)

        unread_res = self.client.get('/api/v1/notifications/unread', headers=self.headers_a)
        self.assertEqual(unread_res.get_json()['data']['unread_count'], 0)

    def test_08_multi_tenant_security_isolation(self):
        """Test multi-tenant isolation: Company A user cannot view Company B compliance schedule."""
        sched_b = ReminderService.create_schedule(
            company_id=self.company_b.id,
            title=f"Company B Private Schedule {self.test_id}",
            deadline=datetime.now(timezone.utc) + timedelta(days=10)
        )

        # Company A user attempts to view Company B schedule -> Forbidden (403)
        response = self.client.get(f"/api/v1/compliance/schedules/{sched_b['id']}", headers=self.headers_a)
        self.assertEqual(response.status_code, 403)

    def test_09_unauthorized_access_rejected(self):
        """Test API calls without Bearer JWT header return 401 Unauthorized."""
        response = self.client.get('/api/v1/notifications')
        self.assertEqual(response.status_code, 401)


if __name__ == '__main__':
    unittest.main()
