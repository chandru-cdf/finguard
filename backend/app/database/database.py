from app import db
import logging

logger = logging.getLogger(__name__)

def init_db(app):
    """
    Creates database tables if they do not exist within application context
    and migrates Phase 6 table columns.
    """
    with app.app_context():
        try:
            db.create_all()
            _migrate_fraud_results_columns()
            logger.info("Database tables initialized successfully via SQLAlchemy.")
        except Exception as e:
            logger.error(f"Error initializing database tables: {str(e)}")
            raise e

def _migrate_fraud_results_columns():
    """Applies schema migrations to add missing Phase 6 columns to fraud_results table."""
    try:
        from sqlalchemy import text
        cols_to_add = [
            ("risk_score", "NUMERIC(5, 2) DEFAULT 0.00"),
            ("fraud_status", "VARCHAR(50) DEFAULT 'Normal'"),
            ("duplicate_flag", "BOOLEAN DEFAULT 0"),
            ("tax_mismatch_flag", "BOOLEAN DEFAULT 0")
        ]
        for col_name, col_type in cols_to_add:
            try:
                db.session.execute(text(f"ALTER TABLE fraud_results ADD COLUMN {col_name} {col_type}"))
                db.session.commit()
            except Exception:
                db.session.rollback()
    except Exception as e:
        logger.warning(f"Column migration notice: {e}")

def reset_db(app):
    """
    Drops and recreates all database tables. (Development/Testing only).
    """
    with app.app_context():
        db.drop_all()
        db.create_all()
        logger.info("Database reset completed successfully.")

