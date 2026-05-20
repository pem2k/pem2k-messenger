"""
Authentication decorator for protecting routes.

Provides login_required decorator that checks for valid user session
before allowing access to protected routes. Returns 401 error if user
is not authenticated.
"""

from functools import wraps
from flask import jsonify, session


def login_required(route_function):
    """    
    Description:
        Decorator to protect routes requiring authentication.

        Checks if user_id exists in session. If not logged in, returns 401 error.
        If logged in, passes request through to the decorated route function.

    Arguments:
        route_function (function): The Flask route function to protect

    Returns:
        function: Wrapped function that checks authentication before executing

    Raises:
        Returns 401 JSON response if user_id not in session
    """
    @wraps(route_function)
    def decorated_function(*args, **kwargs):
        # Check if user_id is in session
        if 'user_id' not in session:
            return jsonify({'error': 'Login required'}), 401

        # User is logged in, continue to the route
        return route_function(*args, **kwargs)
    return decorated_function
