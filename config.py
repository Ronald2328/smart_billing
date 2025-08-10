import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'fallback-secret-key')
    FLASK_ENV = os.getenv('FLASK_ENV', 'production')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Database Configuration
    DB_INSTANCE_CONNECTION_NAME = os.getenv('DB_INSTANCE_CONNECTION_NAME')
    DB_USER = os.getenv('DB_USER')
    DB_PASSWORD = os.getenv('DB_PASSWORD')
    DB_NAME = os.getenv('DB_NAME')
    
    # Google Cloud Configuration
    GOOGLE_CREDENTIALS_PATH = os.getenv('GOOGLE_CREDENTIALS_PATH', 'facturacion.json')
    
    # Application Settings
    APP_NAME = os.getenv('APP_NAME', 'Sistema de Facturación Empresarial')
    APP_VERSION = os.getenv('APP_VERSION', '1.0.0')
    APP_PORT = int(os.getenv('APP_PORT', 5000))
    
    @classmethod
    def get_db_config(cls):
        """Returns database configuration as a dictionary"""
        return {
            'instance_connection_name': cls.DB_INSTANCE_CONNECTION_NAME,
            'user': cls.DB_USER,
            'password': cls.DB_PASSWORD,
            'database': cls.DB_NAME
        }