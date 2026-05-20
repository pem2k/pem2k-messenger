"""
Application entry point for the Flask messaging server.

This module initializes and runs the Flask application with SocketIO support.
It configures the server to listen on all network interfaces (0.0.0.0) and
uses the PORT environment variable for deployment flexibility, defaulting to
port 5000 for local development.
"""

from app import create_app, socketio
import os

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, debug=False, host='0.0.0.0', port=port)