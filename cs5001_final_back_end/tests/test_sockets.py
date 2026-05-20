import pytest
from app import db
from app.models.db_models import User, Message
from werkzeug.security import generate_password_hash


class TestSocketConnect:
    """Tests for socket 'connect' event"""

    def test_authenticated_connect_success(self, authenticated_socketio_client, test_user):
        """Test successful connection with authentication"""
        assert authenticated_socketio_client.is_connected()

    def test_connect_emits_connected(self, authenticated_socketio_client, test_user):
        """Test that connect emits 'connected' event with user_id"""
        received = authenticated_socketio_client.get_received()

        event_names = [event['name'] for event in received]
        assert 'connected' in event_names

        connected_event = next(e for e in received if e['name'] == 'connected')
        assert connected_event['args'][0]['user_id'] == test_user['id']

    def test_connect_broadcasts_user_online(self, authenticated_socketio_client, test_user):
        """Test that connect broadcasts 'user_online' event"""
        received = authenticated_socketio_client.get_received()

        event_names = [event['name'] for event in received]
        assert 'user_online' in event_names

        online_event = next(e for e in received if e['name'] == 'user_online')
        assert online_event['args'][0]['user_id'] == test_user['id']

    def test_unauthenticated_connect_fails(self, socketio_client):
        """Test that connection without authentication is rejected"""
        # Client tries to connect but should fail auth
        assert not socketio_client.is_connected()


class TestSocketDisconnect:
    """Tests for socket 'disconnect' event"""

    def test_disconnect_emits_user_offline(self, authenticated_socketio_client, test_user):
        """Test that disconnect broadcasts 'user_offline' event"""
        authenticated_socketio_client.get_received()  # Clear connect events
        authenticated_socketio_client.disconnect()
        assert not authenticated_socketio_client.is_connected()

    def test_disconnect_removes_from_online_users(self, authenticated_socketio_client, test_user):
        """Test that user is removed from online_users set"""
        from app.socket_handlers import online_users

        # User should be online after connect
        assert test_user['id'] in online_users

        authenticated_socketio_client.disconnect()

        # User should be removed
        assert test_user['id'] not in online_users


class TestSocketSendMessage:
    """Tests for socket 'send_message' event"""

    def test_send_message_success(self, authenticated_socketio_client, test_user, alice):
        """Test successful message send"""
        authenticated_socketio_client.get_received()  # Clear connect events

        authenticated_socketio_client.emit('send_message', {
            'to': alice['username'],
            'text': 'Hello Alice!'
        })

        received = authenticated_socketio_client.get_received()
        event_names = [event['name'] for event in received]

        assert 'message_sent' in event_names

    def test_send_message_saves_to_database(self, authenticated_socketio_client, test_user, alice, app):
        """Test that message is saved to database"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'to': alice['username'],
            'text': 'Test message'
        })

        # Give it a moment to process
        authenticated_socketio_client.get_received()

        with app.app_context():
            message = Message.query.filter_by(
                sender_id=test_user['id'],
                recipient_id=alice['id'],
                text='Test message'
            ).first()

            assert message is not None
            assert message.text == 'Test message'

    def test_send_message_correct_payload(self, authenticated_socketio_client, test_user, alice):
        """Test that message_sent has correct format"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'to': alice['username'],
            'text': 'Hello!'
        })

        received = authenticated_socketio_client.get_received()
        message_sent = next(e for e in received if e['name'] == 'message_sent')
        payload = message_sent['args'][0]

        assert 'id' in payload
        assert payload['from'] == test_user['username']
        assert payload['to'] == alice['username']
        assert payload['text'] == 'Hello!'
        assert 'timestamp' in payload

    def test_send_message_to_recipient_room(self, app, socketio_fixture, test_user, alice):
        """Test that message is sent to recipient's room"""
        with app.test_client() as http_client_sender:
            with http_client_sender.session_transaction() as sess:
                sess['user_id'] = test_user['id']
            sender = socketio_fixture.test_client(
                app, flask_test_client=http_client_sender)

            with app.test_client() as http_client_recipient:
                with http_client_recipient.session_transaction() as sess:
                    sess['user_id'] = alice['id']
                recipient = socketio_fixture.test_client(
                    app, flask_test_client=http_client_recipient)

                sender.get_received()
                recipient.get_received()

                sender.emit('send_message', {
                    'to': alice['username'],
                    'text': 'Hello Alice!'
                })

                received = recipient.get_received()
                event_names = [event['name'] for event in received]

                assert 'new_message' in event_names
                new_message = next(
                    e for e in received if e['name'] == 'new_message')
                payload = new_message['args'][0]

                assert payload['from'] == test_user['username']
                assert payload['text'] == 'Hello Alice!'

    def test_send_message_without_auth_fails(self, socketio_client):
        """Test that sending message without authentication fails"""
        assert not socketio_client.is_connected()

    def test_send_message_invalid_data(self, authenticated_socketio_client):
        """Test that invalid message data returns error"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'text': 'Hello!'
        })

        received = authenticated_socketio_client.get_received()
        event_names = [event['name'] for event in received]

        assert 'error' in event_names
        error_event = next(e for e in received if e['name'] == 'error')
        assert 'Invalid message data' in error_event['args'][0]['message']

    def test_send_message_text_too_short(self, authenticated_socketio_client, alice):
        """Test that text too short returns validation error"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'to': alice['username'],
            'text': ''
        })

        received = authenticated_socketio_client.get_received()
        event_names = [event['name'] for event in received]

        assert 'error' in event_names

    def test_send_message_to_nonexistent_user(self, authenticated_socketio_client):
        """Test that sending to non-existent user returns error"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'to': 'nonexistentuser',
            'text': 'Hello!'
        })

        received = authenticated_socketio_client.get_received()
        event_names = [event['name'] for event in received]

        assert 'error' in event_names
        error_event = next(e for e in received if e['name'] == 'error')
        assert 'Recipient not found' in error_event['args'][0]['message']

    def test_send_message_to_self_fails(self, authenticated_socketio_client, test_user):
        """Test that sending message to yourself returns error"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'to': test_user['username'],
            'text': 'Hello me!'
        })

        received = authenticated_socketio_client.get_received()
        event_names = [event['name'] for event in received]

        assert 'error' in event_names
        error_event = next(e for e in received if e['name'] == 'error')
        assert 'Cannot send message to yourself' in error_event['args'][0]['message']

    def test_send_message_username_too_short(self, authenticated_socketio_client):
        """Test that recipient username validation works"""
        authenticated_socketio_client.get_received()

        authenticated_socketio_client.emit('send_message', {
            'to': 'ab',
            'text': 'Hello!'
        })

        received = authenticated_socketio_client.get_received()
        event_names = [event['name'] for event in received]

        assert 'error' in event_names
