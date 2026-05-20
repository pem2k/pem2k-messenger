"""
Database initialization script.

Creates all database tables defined in SQLAlchemy models. This script
should be run once before first use of the application to set up the
database schema. Safe to run multiple times as create_all() only creates
missing tables.
"""

from app import create_app, db
from app.models.db_models import User, Message

app = create_app()

with app.app_context():
    db.create_all()
    print("Database tables created")
