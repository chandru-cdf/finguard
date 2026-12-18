from datetime import datetime, timezone
from flask import Blueprint, jsonify
from sqlalchemy import text
from app import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/', methods=['GET'])
def root():
    """Root status verification endpoint."""
    return jsonify({
        "status": "success",
        "message": "FinGuard Backend API Platform Operational",
        "version": "1.0.0",
        "phase": "Phase 12 – Final Release & Production Ready"
    }), 200

@main_bp.route('/api/health', methods=['GET'])
@main_bp.route('/api/v1/health', methods=['GET'])
def health_check():
    """Dynamic system health check endpoint."""
    db_status = "healthy"
    try:
        db.session.execute(text('SELECT 1'))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return jsonify({
        "status": "ok" if db_status == "healthy" else "degraded",
        "database": db_status,
        "authentication": "JWT Active",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200 if db_status == "healthy" else 503
