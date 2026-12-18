import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from .env file
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    """Base Configuration Class for FinGuard Backend Application."""
    
    # Core Flask Config
    SECRET_KEY = os.getenv('SECRET_KEY', 'finguard_super_secret_dev_key_2026')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() in ('true', '1', 't')
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'finguard_jwt_secret_token_key_2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=86400)  # Token valid for 24 hours
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    
    _db_url = os.getenv('DATABASE_URL', '')
    if _db_url.startswith('sqlite') or not _db_url:
        _db_file = os.path.join(basedir, 'finguard.db')
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{_db_file}'
        SQLALCHEMY_ENGINE_OPTIONS = {}
    else:
        SQLALCHEMY_DATABASE_URI = _db_url
        SQLALCHEMY_ENGINE_OPTIONS = {
            'pool_size': int(os.getenv('DB_POOL_SIZE', 10)),
            'pool_recycle': int(os.getenv('DB_POOL_RECYCLE', 3600)),
            'pool_timeout': int(os.getenv('DB_POOL_TIMEOUT', 30)),
            'max_overflow': int(os.getenv('DB_MAX_OVERFLOW', 20))
        }
    
    # Uploads Directory Configuration
    UPLOAD_FOLDER = os.path.join(basedir, 'app', os.getenv('UPLOAD_FOLDER', 'uploads'))
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16 MB max limit
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tif', 'tiff', 'csv', 'xlsx'}
    
    # Blockchain / Web3 Configuration
    GANACHE_URL = os.getenv('GANACHE_URL', 'http://127.0.0.1:7545')
    BLOCKCHAIN_RPC_URL = os.getenv('BLOCKCHAIN_RPC_URL', os.getenv('GANACHE_URL', 'http://127.0.0.1:7545'))
    BLOCKCHAIN_CONTRACT_ADDRESS = os.getenv('BLOCKCHAIN_CONTRACT_ADDRESS', '')
    BLOCKCHAIN_ACCOUNT = os.getenv('BLOCKCHAIN_ACCOUNT', '')
    BLOCKCHAIN_PRIVATE_KEY = os.getenv('BLOCKCHAIN_PRIVATE_KEY', os.getenv('PRIVATE_KEY', ''))
    BLOCKCHAIN_CHAIN_ID = int(os.getenv('BLOCKCHAIN_CHAIN_ID', '5777'))


class DevelopmentConfig(Config):
    """Development Environment Configuration."""
    DEBUG = True

class ProductionConfig(Config):
    """Production Environment Configuration."""
    DEBUG = False

# Configuration mapping dictionary
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
