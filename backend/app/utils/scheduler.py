import threading
import time
from datetime import datetime, timezone

def start_background_scheduler(app):
    """
    Starts a background daemon thread that periodically checks for upcoming
    compliance reminders (7 days before deadline) and overdue submissions.
    """
    def run_periodic_checks():
        while True:
            try:
                with app.app_context():
                    from app.services.reminder_service import ReminderService
                    ReminderService.check_and_process_reminders()
            except Exception as e:
                print(f"Background Scheduler Exception: {e}")
            # Run check every 3600 seconds (1 hour)
            time.sleep(3600)

    thread = threading.Thread(target=run_periodic_checks, daemon=True)
    thread.start()
    print("FinGuard Background Reminder Scheduler initialized successfully!")
