from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from app.models.db_models import User, Message
from app import create_app, db, socketio
import pytest
import os
import sys
from pathlib import Path

# Adds parent directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(scope='function')
def app():
    """Create and configure a new app instance for each test."""
    # Create app with test config
    test_app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',  # In-memory test DB
        'SECRET_KEY': 'test-secret-key',
        'WTF_CSRF_ENABLED': False,
        'SESSION_COOKIE_SECURE': False
    })

    # Create the database and tables
    with test_app.app_context():
        db.create_all()
        yield test_app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture(scope='function')
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()


@pytest.fixture(scope='function')
def test_user(app):
    """Create a test user in the database."""
    with app.app_context():
        user = User(
            username='testuser',
            password_hash=generate_password_hash('password123')
        )
        db.session.add(user)
        db.session.commit()
        db.session.refresh(user)  # Get the ID
        return {
            'id': user.id,
            'username': 'testuser',
            'password': 'password123'  # Plain text for testing login
        }


@pytest.fixture(scope='function')
def authenticated_client(client, test_user):
    """Fixture that returns a logged-in client"""
    client.post('/api/login', json={
        'username': test_user['username'],
        'password': test_user['password']
    })
    return client


@pytest.fixture(scope='function')
def multiple_users(app):
    """Create multiple users in the database"""
    with app.app_context():
        users = [
            User(username='alice', password_hash=generate_password_hash('password123')),
            User(username='bob', password_hash=generate_password_hash('password123')),
            User(username='charlie',
                 password_hash=generate_password_hash('password123'))
        ]
        for user in users:
            db.session.add(user)
        db.session.commit()

        return [{'username': u.username, 'id': u.id} for u in users]


@pytest.fixture(scope='function')
def sample_messages(app, test_user, multiple_users):
    """Create sample messages in the database"""
    with app.app_context():
        # Get alice and bob from multiple_users list
        alice = multiple_users[0]  # alice
        bob = multiple_users[1]     # bob

        messages = [
            # Alice sends to testuser
            Message(
                sender_id=alice['id'],
                recipient_id=test_user['id'],
                text='Hello from Alice!',
                timestamp=datetime.now() - timedelta(hours=3)
            ),
            # testuser sends to Alice
            Message(
                sender_id=test_user['id'],
                recipient_id=alice['id'],
                text='Hi Alice, this is testuser',
                timestamp=datetime.now() - timedelta(hours=2)
            ),
            # Alice sends to testuser again
            Message(
                sender_id=alice['id'],
                recipient_id=test_user['id'],
                text='How are you?',
                timestamp=datetime.now() - timedelta(hours=1)
            ),
            # Bob sends to testuser
            Message(
                sender_id=bob['id'],
                recipient_id=test_user['id'],
                text='Hey from Bob!',
                timestamp=datetime.now()
            )
        ]

        for msg in messages:
            db.session.add(msg)
        db.session.commit()

        return messages


@pytest.fixture
def alice(multiple_users):
    return multiple_users[0]


@pytest.fixture
def bob(multiple_users):
    return multiple_users[1]

# Socket test fixtures:


@pytest.fixture(scope='function')
def socketio_fixture(app):
    """Provide socketio instance for testing"""
    return socketio


@pytest.fixture(scope='function')
def socketio_client(app, socketio_fixture):
    """Create an unauthenticated socket client"""
    return socketio_fixture.test_client(app, flask_test_client=app.test_client())


@pytest.fixture(scope='function')
def authenticated_socketio_client(app, socketio_fixture, test_user):
    """Create an authenticated socket client"""
    with app.test_client() as http_client:
        with http_client.session_transaction() as sess:
            sess['user_id'] = test_user['id']

        socket_client = socketio_fixture.test_client(
            app, flask_test_client=http_client)
        yield socket_client

        if socket_client.is_connected():
            socket_client.disconnect()


@pytest.fixture(scope='function')
def socketio_client(app, socketio_fixture):
    """Create an unauthenticated socket client"""
    # Don't set session, so it should fail auth
    http_client = app.test_client()
    return socketio_fixture.test_client(app, flask_test_client=http_client)
