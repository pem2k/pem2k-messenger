"""
WebSocket event handlers for real-time messaging functionality.

Manages WebSocket connections, user presence tracking, and real-time message
delivery. Implements three main handlers: connection authentication, disconnection
cleanup, and message transmission. Uses room-based routing to deliver messages
to specific users.
"""

from flask import session, request
from flask_socketio import emit, join_room, leave_room, disconnect
from . import socketio, db
from .models.db_models import User, Message
from .models.pydantic_models import SendMessage
from pydantic import ValidationError
from datetime import datetime

# Track online users (for future online status feature)
online_users = set()


@socketio.on('connect')
def handle_connect():
    """
    Description:
        Authenticate WebSocket connection and set up user's personal room.

        Verifies user session, joins user to their personal room for targeted
        message delivery, tracks online status, and broadcasts connection.

    Arguments:
        None (uses session data)

    Returns:
        bool: False if authentication fails, None otherwise

    Emits:
        connected: {'user_id': int} - Confirmation to client
        user_online: {'user_id': int} - Broadcast to all clients

    """
    # Check authentication
    if 'user_id' not in session:
        print('Unauthorized connection attempt')
        disconnect()
        return False

    user_id = session['user_id']

    # Join room named with their user_id
    # This allows us to send messages specifically to this user
    join_room(str(user_id))

    # Track as online
    online_users.add(user_id)

    print(f'User {user_id} connected, socket ID: {request.sid}')

    # Confirm connection to client
    emit('connected', {'user_id': user_id})

    # Broadcast that this user is online (for future feature)
    emit('user_online', {'user_id': user_id}, broadcast=True)


@socketio.on('disconnect')
def handle_disconnect():
    """
    Description:
        Clean up user state when WebSocket connection closes.

        Removes user from their personal room, updates online status,
        and broadcasts offline status to other connected clients.

    Arguments:
        None (uses session data)

    Returns:
        None

    Emits:
        user_offline: {'user_id': int} - Broadcast to all clients

    Notes:
        - Only processes if user_id exists in session
        - Removes from room and online_users set
        - Offline broadcast for future presence feature
    """
    if 'user_id' in session:
        user_id = session['user_id']
        leave_room(str(user_id))
        online_users.discard(user_id)

        print(f'User {user_id} disconnected')

        # Broadcast offline status
        emit('user_offline', {'user_id': user_id}, broadcast=True)


@socketio.on('send_message')
def handle_send_message(data):
    """
    Description:
        Process and deliver real-time messages via WebSocket.

        Validates authentication and input using Pydantic, saves message to 
        database, delivers to recipient's room if online, and confirms to sender.

    Arguments:
        data (dict): Client message data
            {'to': str, 'text': str}

    Returns:
        None

    Emits:
        error: {'message': str, 'details': list} - On validation or database failure
        new_message: Message payload to recipient's room
        message_sent: Message payload confirmation to sender

    Message Payload:
        {
            'id': int,
            'from': str,
            'to': str,
            'text': str,
            'timestamp': str  # ISO format
        }

    Error Messages:
        - 'Not authenticated'
        - 'Invalid message data' (with Pydantic validation details)
        - 'Recipient not found'
        - 'Cannot send message to yourself'
        - 'Failed to save message'

    Notes:
        - Uses Pydantic SendMessage model for validation
        - Commits to database before emitting
        - Recipient receives only if currently connected
        - Sender always receives confirmation
        - Database rollback on error
    """
    # Validate authentication
    if 'user_id' not in session:
        emit('error', {'message': 'Not authenticated'})
        return

    sender_id = session['user_id']

    # Validate input with Pydantic
    try:
        message_data = SendMessage(**data)
    except ValidationError as exception:
        emit('error', {'message': 'Invalid message data',
             'details': exception.errors()})
        return

    # Look up sender and recipient
    sender = db.session.get(User, sender_id)
    recipient = User.query.filter_by(username=message_data.to).first()

    if not recipient:
        emit('error', {'message': 'Recipient not found'})
        return

    # Can't send to yourself
    if recipient.id == sender_id:
        emit('error', {'message': 'Cannot send message to yourself'})
        return

    # Create and save message
    new_message = Message(
        sender_id=sender_id,
        recipient_id=recipient.id,
        text=message_data.text,
        timestamp=datetime.utcnow()
    )

    try:
        db.session.add(new_message)
        db.session.commit()
    except Exception as exception:
        db.session.rollback()
        print(f'Database error: {exception}')
        emit('error', {'message': 'Failed to save message'})
        return

    # Prepare message payload
    message_payload = {
        'id': new_message.id,
        'from': sender.username,
        'to': recipient.username,
        'text': message_data.text,
        'timestamp': new_message.timestamp.isoformat()
    }

    # Send to recipient's room (if they're online)
    emit('new_message', message_payload, room=str(recipient.id))

    # Send confirmation back to sender
    emit('message_sent', message_payload)

    print(
        f'Message from {sender.username} to {recipient.username}: {message_data.text[:50]}...')
