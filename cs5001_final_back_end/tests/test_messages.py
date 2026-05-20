from app.models.db_models import User
from app import db
from werkzeug.security import generate_password_hash
from datetime import datetime


class TestGetInbox:
    """Tests for GET /api/messages endpoint"""

    def test_get_inbox_success(self, authenticated_client, sample_messages):
        """Test getting inbox successfully"""
        response = authenticated_client.get('/api/messages')

        assert response.status_code == 200
        data = response.get_json()
        assert 'messages' in data
        assert isinstance(data['messages'], list)

    def test_get_inbox_contains_received_messages(self, authenticated_client, sample_messages):
        """Test inbox contains all received messages"""
        response = authenticated_client.get('/api/messages')

        data = response.get_json()
        messages = data['messages']

        # testuser should have received 3 messages (2 from alice, 1 from bob)
        assert len(messages) == 3

        # Check message senders
        senders = [msg['from'] for msg in messages]
        assert senders.count('alice') == 2
        assert senders.count('bob') == 1

    def test_get_inbox_not_sent_messages(self, authenticated_client, sample_messages):
        """Test inbox does not contain sent messages"""
        response = authenticated_client.get('/api/messages')

        data = response.get_json()
        messages = data['messages']

        # None of the messages should be FROM testuser
        for msg in messages:
            assert msg['from'] != 'testuser'

    def test_get_inbox_ordered_newest_first(self, authenticated_client, sample_messages):
        """Test inbox is ordered by timestamp (newest first)"""
        response = authenticated_client.get('/api/messages')

        data = response.get_json()
        messages = data['messages']

        # First message should be from Bob (most recent)
        assert messages[0]['from'] == 'bob'
        assert messages[0]['text'] == 'Hey from Bob!'

        # Convert timestamps and verify ordering
        timestamps = [datetime.fromisoformat(
            msg['timestamp']) for msg in messages]
        for i in range(len(timestamps) - 1):
            assert timestamps[i] > timestamps[i +
                                              1], "Messages should be ordered newest first"

    def test_get_inbox_empty(self, authenticated_client):
        """Test empty inbox when no messages received"""
        response = authenticated_client.get('/api/messages')

        assert response.status_code == 200
        data = response.get_json()
        assert data['messages'] == []

    def test_get_inbox_message_format(self, authenticated_client, sample_messages):
        """Test that messages have correct format"""
        response = authenticated_client.get('/api/messages')

        data = response.get_json()
        messages = data['messages']

        for msg in messages:
            assert 'id' in msg
            assert 'from' in msg
            assert 'text' in msg
            assert 'timestamp' in msg
            assert isinstance(msg['id'], int)
            assert isinstance(msg['from'], str)
            assert isinstance(msg['text'], str)

    def test_get_inbox_not_authenticated(self, client):
        """Test inbox requires authentication"""
        response = client.get('/api/messages')

        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data


class TestGetConversation:
    """Tests for GET /api/messages/conversation/<username> endpoint"""

    def test_get_conversation_success(self, authenticated_client, sample_messages, alice):
        """Test getting conversation successfully"""
        response = authenticated_client.get(
            f'/api/messages/conversation/{alice["username"]}')

        assert response.status_code == 200
        data = response.get_json()
        assert 'messages' in data
        assert isinstance(data['messages'], list)

    def test_get_conversation_bidirectional(self, authenticated_client, sample_messages, alice):
        """Test conversation includes messages in both directions"""
        response = authenticated_client.get(
            f'/api/messages/conversation/{alice["username"]}')

        data = response.get_json()
        messages = data['messages']

        # Should have 3 messages total (2 from alice to testuser, 1 from testuser to alice)
        assert len(messages) == 3

        # Check we have messages going both ways
        from_alice = [msg for msg in messages if msg['from'] == 'alice']
        from_testuser = [msg for msg in messages if msg['from'] == 'testuser']

        assert len(from_alice) == 2
        assert len(from_testuser) == 1

    def test_get_conversation_ordered_oldest_first(self, authenticated_client, sample_messages, alice):
        """Test conversation is ordered chronologically (oldest first)"""
        response = authenticated_client.get(
            f'/api/messages/conversation/{alice["username"]}')

        data = response.get_json()
        messages = data['messages']

        # First message should be oldest (from alice)
        assert messages[0]['from'] == 'alice'
        assert messages[0]['text'] == 'Hello from Alice!'

        # Verify chronological ordering
        timestamps = [datetime.fromisoformat(
            msg['timestamp']) for msg in messages]
        for i in range(len(timestamps) - 1):
            assert timestamps[i] < timestamps[i +
                                              1], "Messages should be ordered chronologically"

    def test_get_conversation_is_mine_flag(self, authenticated_client, sample_messages, alice):
        """Test is_mine flag is set correctly"""
        response = authenticated_client.get(
            f'/api/messages/conversation/{alice["username"]}')

        data = response.get_json()
        messages = data['messages']

        for msg in messages:
            assert 'is_mine' in msg
            # is_mine should be True when from testuser, False when from alice
            if msg['from'] == 'testuser':
                assert msg['is_mine'] is True
            else:
                assert msg['is_mine'] is False

    def test_get_conversation_excludes_other_users(self, authenticated_client, sample_messages, alice, bob):
        """Test conversation only includes messages between the two users"""
        response = authenticated_client.get(
            f'/api/messages/conversation/{alice["username"]}')

        data = response.get_json()
        messages = data['messages']

        # Should NOT include messages from/to bob
        for msg in messages:
            assert msg['from'] != 'bob'
            assert msg['to'] != 'bob'

    def test_get_conversation_empty(self, authenticated_client, bob):
        """Test conversation when no messages exist"""
        # Bob hasn't exchanged messages with testuser yet
        # (bob only sent a message, but testuser didn't reply in our fixture)
        # Let's use a completely fresh user
        with authenticated_client.application.app_context():
            new_user = User(
                username='newuser',
                password_hash=generate_password_hash('password123')
            )
            db.session.add(new_user)
            db.session.commit()

        response = authenticated_client.get(
            '/api/messages/conversation/newuser')

        assert response.status_code == 200
        data = response.get_json()
        assert data['messages'] == []

    def test_get_conversation_user_not_found(self, authenticated_client):
        """Test conversation with non-existent user returns 404"""
        response = authenticated_client.get(
            '/api/messages/conversation/nonexistent')

        assert response.status_code == 404
        data = response.get_json()
        assert 'error' in data
        assert 'User not found' in data['error']

    def test_get_conversation_message_format(self, authenticated_client, sample_messages, alice):
        """Test messages have correct format"""
        response = authenticated_client.get(
            f'/api/messages/conversation/{alice["username"]}')

        data = response.get_json()
        messages = data['messages']

        for msg in messages:
            assert 'id' in msg
            assert 'from' in msg
            assert 'to' in msg
            assert 'text' in msg
            assert 'timestamp' in msg
            assert 'is_mine' in msg
            assert isinstance(msg['id'], int)
            assert isinstance(msg['from'], str)
            assert isinstance(msg['to'], str)
            assert isinstance(msg['text'], str)
            assert isinstance(msg['is_mine'], bool)

    def test_get_conversation_not_authenticated(self, client, alice):
        """Test conversation requires authentication"""
        response = client.get(
            f'/api/messages/conversation/{alice["username"]}')

        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
