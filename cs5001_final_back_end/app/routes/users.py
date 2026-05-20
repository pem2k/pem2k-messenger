"""
User management route for messaging application.

Provides endpoint for retrieving user list to enable user discovery
and conversation initiation. The route requires authentication via the
login_required decorator.
"""

from flask import Blueprint, jsonify, session
from ..models.db_models import User
from .auth_wrapper import login_required

bp = Blueprint('users', __name__, url_prefix='/api')


@bp.route('/users', methods=['GET'])
@login_required
def get_users():
    """
    Description:
        Get list of all users available for messaging.

        Retrieves all users from database excluding the authenticated user.
        Used to populate user selection UI in messaging interface.

    Arguments:
        None

    Returns:
        tuple: (JSON response, HTTP status code)
            - 200: Users retrieved successfully
            - 401: Not authenticated

    Response Body (success):
        {
            'users': [
                {
                    'id': int,
                    'username': str
                },
                ...
            ]
        }
    """
    users = User.query.all()

    user_list = []
    for user in users:
        if user.id != session['user_id']:
            user_list.append({
                'id': user.id,
                'username': user.username
            })

    return jsonify({'users': user_list}), 200
