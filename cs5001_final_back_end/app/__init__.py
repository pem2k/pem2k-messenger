"""
Application factory module for Flask messaging application.

Initializes Flask extensions (SQLAlchemy, SocketIO, CORS) and provides
create_app factory function for creating configured application instances
with different settings for production and testing environments.
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO
import config
from flask_cors import CORS

db = SQLAlchemy()
socketio = SocketIO()


def create_app(test_config=None):
    """
    Description:
        Application factory function that creates and configures Flask app.

        Initializes database, WebSocket support, CORS settings, and registers
        all route blueprints. Uses application factory pattern to allow
        multiple app instances with different configurations.

    Arguments:
        None (loads configuration from config.py)

    Returns:
        Flask: Configured Flask application instance

    Configuration:
        - Database: SQLAlchemy with settings from config.py
        - CORS: Enabled with credentials support for cross-origin requests
        - SocketIO: Real-time WebSocket support with open CORS policy
        - Blueprints: auth, messages, users routes registered

    Notes:
        - Socket handlers imported within app context to access app instance
        - Extension initialization uses init_app() pattern for flexibility
    """
    app = Flask(__name__)
    if test_config is None:
        # Production: load from config.py
        app.config.from_object(config)
    else:
        # Testing: use provided test config
        app.config.update(test_config)

    CORS(app,
         origins=['http://localhost:3000',
                  'https://pem2k-messenger.netlify.app'],
         supports_credentials=True)

    db.init_app(app)
    socketio.init_app(
        app,
        cors_allowed_origins=['http://localhost:3000',
                              'https://pem2k-messenger.netlify.app'],
        manage_session=False,
    )

    # Register blueprints
    from .routes import auth
    from .routes import messages
    from .routes import users
    app.register_blueprint(auth.bp)
    app.register_blueprint(messages.bp)
    app.register_blueprint(users.bp)

    with app.app_context():
        from . import socket_handlers

    return app
