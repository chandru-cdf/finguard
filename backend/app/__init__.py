import os
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

# Initialize Flask extensions globally
db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()

def create_app(config_name='default'):
    """
    Application Factory Pattern for FinGuard Backend Application.
    Initializes Flask app, registers ORM models, extensions, and REST API blueprints.
    """
    flask_app = Flask(__name__)

    # Load configuration
    from config import config_by_name
    flask_app.config.from_object(config_by_name[config_name])

    # Ensure physical upload directory exists
    os.makedirs(flask_app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize Extensions
    db.init_app(flask_app)
    jwt.init_app(flask_app)
    cors.init_app(flask_app)
    # JWT Custom User Identity Loader
    @jwt.user_identity_loader
    def user_identity_lookup(identity):
        if isinstance(identity, dict):
            return str(identity.get('user_id', ''))
        return str(identity)

    # JWT Error Handlers
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            'status': 'error',
            'message': 'Authorization header with valid Bearer JWT token is missing.'
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'status': 'error',
            'message': 'Invalid JWT Token.'
        }), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'status': 'error',
            'message': 'JWT Token has expired. Please login again.'
        }), 401

    # Import models within app context
    from app.models import Company, User, Document, ExtractedData, FraudResult, TaxCompliance, TamperingResult, BlockchainRecord, AuditReport, Notification, ComplianceSchedule, DeviceToken  # noqa: F401

    # Register Blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.company import company_bp
    from app.routes.document import document_bp
    from app.routes.notification import notification_bp
    from app.routes.ocr import ocr_bp
    from app.routes.ml import ml_bp
    from app.routes.blockchain import blockchain_bp
    from app.routes.compliance import compliance_bp
    from app.routes.reports import reports_bp
    from app.routes.analytics import analytics_bp

    flask_app.register_blueprint(main_bp)
    flask_app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    flask_app.register_blueprint(company_bp, url_prefix='/api/v1/companies')
    flask_app.register_blueprint(document_bp, url_prefix='/api/v1/documents')
    flask_app.register_blueprint(notification_bp, url_prefix='/api/v1/notifications')
    flask_app.register_blueprint(ocr_bp, url_prefix='/api/v1/ocr')
    flask_app.register_blueprint(ml_bp, url_prefix='/api/v1/ml')
    flask_app.register_blueprint(blockchain_bp, url_prefix='/api/v1/blockchain')
    flask_app.register_blueprint(compliance_bp, url_prefix='/api/v1/compliance')
    flask_app.register_blueprint(reports_bp, url_prefix='/api/v1')
    flask_app.register_blueprint(analytics_bp, url_prefix='/api/v1/analytics')

    # Register CLI database command
    @flask_app.cli.command("init-db")
    def init_db_cmd():
        """CLI Command to initialize MySQL database tables."""
        from app.database import init_db
        init_db(flask_app)
        print("Database tables created successfully!")

    return flask_app
