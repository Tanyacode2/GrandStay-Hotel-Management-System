"""
Configuration Settings for Hotel Booking Management System.
------------------------------------------------------------
This file loads environment variables from the `.env` file using python-dotenv.
It securely exposes application-wide configurations such as database credentials
and Flask secret keys.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Define base directory (points to root folder of this project)
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file in the base directory
load_dotenv(BASE_DIR / ".env")


class Config:
    """Base Configuration class."""

    # Flask Configuration
    SECRET_KEY = os.getenv("SECRET_KEY", "default-dev-secret-key")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"

    # MySQL Database Configuration
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", 3306))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "hotel_booking_db")
    DB_SSL_CA = os.getenv("DB_SSL_CA", "/etc/secrets/isrgrootx1.pem")
    DB_SSL_VERIFY_CERT = os.getenv("DB_SSL_VERIFY_CERT", "True") == "True"
    # Database connection dictionary (used by mysql-connector)
    @classmethod
    def get_db_config(cls):
        return {
            "host": cls.DB_HOST,
            "port": cls.DB_PORT,
            "user": cls.DB_USER,
            "password": cls.DB_PASSWORD,
            "database": cls.DB_NAME,
        }
