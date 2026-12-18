from app.routes.main import main_bp
from app.routes.auth import auth_bp
from app.routes.company import company_bp
from app.routes.document import document_bp
from app.routes.notification import notification_bp
from app.routes.ocr import ocr_bp
from app.routes.ml import ml_bp
from app.routes.blockchain import blockchain_bp
from app.routes.reports import reports_bp

__all__ = [
    'main_bp',
    'auth_bp',
    'company_bp',
    'document_bp',
    'notification_bp',
    'ocr_bp',
    'ml_bp',
    'blockchain_bp',
    'reports_bp'
]
