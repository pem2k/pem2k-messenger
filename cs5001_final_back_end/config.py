"""
Configuration module for the Flask messaging application.

Loads environment variables from .env file and configures database connection
settings. Handles both local SQLite and production PostgreSQL (Heroku) database
URLs. Validates that required SECRET_KEY is present for session management.
"""

import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is not set")

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///messages.db')
if DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

SQLALCHEMY_DATABASE_URI = DATABASE_URL
SQLALCHEMY_TRACK_MODIFICATIONS = os.getenv(
    'SQLALCHEMY_TRACK_MODIFICATIONS', 'False') == 'True'
