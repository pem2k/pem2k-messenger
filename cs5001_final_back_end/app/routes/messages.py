"""
Message retrieval routes for messaging application.

Provides endpoints for fetching message history including user inbox
(all received messages) and bidirectional conversations between two users.
All routes require authentication via the login_required decorator.
"""

from flask import Blueprint, request, jsonify, session
from app import db
from ..models.db_models import User, Message
from ..models.pydantic_models import SendMessage
from .auth_wrapper import login_required
from flask_socketio import SocketIO, emit
from pydantic import ValidationError

# Create blueprint for message routes
bp = Blueprint('messages', __name__, url_prefix='/api/messages')


@bp.route('', methods=['GET'])
@login_required
def get_inbox():
    """
    Description:
        Get all messages received by the authenticated user.

        Retrieves all messages where the current user is the recipient,
        ordered by timestamp (newest first).

    Arguments:
        None

    Returns:
        tuple: (JSON response, HTTP status code)
            - 200: Messages retrieved successfully
            - 401: Not authenticated

    Response Body (success):
        {
            'messages': [
                {
                    'id': int,
                    'from': str,
                    'text': str,
                    'timestamp': str
                },
                ...
            ]
        }
    """
    user_id = session['user_id']

    # Get all messages where current user is the recipient
    messages = Message.query.filter_by(
        recipient_id=user_id).order_by(Message.timestamp.desc()).all()

    # Format messages for response
    inbox = []
    for msg in messages:
        inbox.append({
            'id': msg.id,
            'from': msg.sender.username,
            'text': msg.text,
            'timestamp': msg.timestamp.isoformat()
        })

    return jsonify({'messages': inbox}), 200


@bp.route('/conversation/<username>', methods=['GET'])
@login_required
def get_conversation(username):
    """
    Description:
        Get full bidirectional conversation with another user.

        Verifies the other user exists, retrieves all messages between
        the authenticated user and specified user (both directions),
        ordered by timestamp (oldest first).

    Arguments:
        username (str): Username of the other conversation participant

    Returns:
        tuple: (JSON response, HTTP status code)
            - 200: Conversation retrieved successfully
            - 401: Not authenticated
            - 404: User not found

    Response Body (success):
        {
            'messages': [
                {
                    'id': int,
                    'from': str,
                    'to': str,
                    'text': str,
                    'timestamp': str,
                    'is_mine': bool
                },
                ...
            ]
        }
    """
    user_id = session['user_id']

    # Find the other user
    other_user = User.query.filter_by(username=username).first()
    if not other_user:
        return jsonify({'error': 'User not found'}), 404

    # Get all messages between us (both directions)
    messages = Message.query.filter(
        db.or_(
            db.and_(Message.sender_id == user_id,
                    Message.recipient_id == other_user.id),
            db.and_(Message.sender_id == other_user.id,
                    Message.recipient_id == user_id)
        )
    ).order_by(Message.timestamp.asc()).all()

    # Format response
    conversation = []
    for msg in messages:
        conversation.append({
            'id': msg.id,
            'from': msg.sender.username,
            'to': msg.recipient.username,
            'text': msg.text,
            'timestamp': msg.timestamp.isoformat(),
            'is_mine': msg.sender_id == user_id
        })

    return jsonify({'messages': conversation}), 200
