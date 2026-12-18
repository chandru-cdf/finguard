import os
import multiprocessing

# Gunicorn WSGI Server Production Configuration for FinGuard Backend

bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
workers = int(os.getenv('GUNICORN_WORKERS', multiprocessing.cpu_count() * 2 + 1))
worker_class = 'sync'
timeout = int(os.getenv('GUNICORN_TIMEOUT', 120))  # 120 seconds timeout for OCR & PDF generation
keepalive = 5
max_requests = 1000
max_requests_jitter = 50

# Logging
accesslog = '-'
errorlog = '-'
loglevel = os.getenv('GUNICORN_LOG_LEVEL', 'info')

# Security & Headers
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190
