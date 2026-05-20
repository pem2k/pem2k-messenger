import pytest
from app.models.db_models import User
from app import db


class TestRegister:
    """Tests for /api/register endpoint"""

    def test_register_success(self, client):
        """Test successful user registration"""
        response = client.post('/api/register', json={
            'username': 'newuser',
            'password': 'password123'
        })

        assert response.status_code == 201
        data = response.get_json()
        assert data['message'] == 'User created successfully'
        assert data['user']['username'] == 'newuser'
        assert 'id' in data['user']
        # Password should not be in response
        assert 'password' not in data['user']

    def test_register_duplicate_username(self, client, test_user):
        """Test registration with existing username returns 409"""
        response = client.post('/api/register', json={
            'username': test_user['username'],  # Username already exists
            'password': 'password123'
        })

        assert response.status_code == 409
        data = response.get_json()
        assert 'Username already exists' in data['error']

    def test_register_short_username(self, client):
        """Test registration with username too short"""
        response = client.post('/api/register', json={
            'username': 'ab',  # Less than 3 characters
            'password': 'password123'
        })

        assert response.status_code == 400
        data = response.get_json()
        assert data['error'] == 'Validation failed'

    def test_register_short_password(self, client):
        """Test registration with password too short"""
        response = client.post('/api/register', json={
            'username': 'validuser',
            'password': 'short'  # Less than 8 characters
        })

        assert response.status_code == 400
        data = response.get_json()
        assert data['error'] == 'Validation failed'

    def test_register_strips_whitespace(self, client):
        """Test that username whitespace is stripped"""
        response = client.post('/api/register', json={
            'username': '  testuser  ',  # Whitespace around username
            'password': 'password123'
        })

        assert response.status_code == 201
        data = response.get_json()
        assert data['user']['username'] == 'testuser'  # No whitespace


class TestLogin:
    """Tests for /api/login endpoint"""

    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post('/api/login', json={
            'username': test_user['username'],
            'password': test_user['password']
        })

        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Login successful'
        assert data['user']['username'] == test_user['username']
        assert 'password' not in data['user']

    def test_login_wrong_password(self, client, test_user):
        """Test login with incorrect password"""
        response = client.post('/api/login', json={
            'username': test_user['username'],
            'password': 'wrongpassword'
        })

        assert response.status_code == 401
        data = response.get_json()
        assert 'Invalid username or password' in data['error']

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent username"""
        response = client.post('/api/login', json={
            'username': 'doesnotexist',
            'password': 'password123'
        })

        assert response.status_code == 401
        data = response.get_json()
        assert 'Invalid username or password' in data['error']

    def test_login_missing_fields(self, client):
        """Test login with missing required fields"""
        response = client.post('/api/login', json={
            'username': 'testuser'
            # Missing password
        })

        assert response.status_code == 400
        data = response.get_json()
        assert data['error'] == 'Validation failed'

    def test_login_creates_session(self, client, test_user):
        """Test that login creates a session with user_id"""
        with client:
            response = client.post('/api/login', json={
                'username': test_user['username'],
                'password': test_user['password']
            })

            assert response.status_code == 200
            # Check that session was created (Flask test client keeps session)
            with client.session_transaction() as session:
                assert 'user_id' in session
                assert session['user_id'] == test_user['id']


class TestLogout:
    """Tests for /api/logout endpoint"""

    def test_logout_success(self, client, test_user):
        """Test successful logout"""
        # First login
        client.post('/api/login', json={
            'username': test_user['username'],
            'password': test_user['password']
        })

        # Then logout
        response = client.post('/api/logout')

        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Logout successful'

    def test_logout_clears_session(self, client, test_user):
        """Test that logout clears the session"""
        with client:
            # Login
            client.post('/api/login', json={
                'username': test_user['username'],
                'password': test_user['password']
            })

            # Logout
            client.post('/api/logout')

            # Verify session is cleared
            with client.session_transaction() as session:
                assert 'user_id' not in session

    def test_logout_not_logged_in(self, client):
        """Test logout without being logged in returns 401"""
        response = client.post('/api/logout')

        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data
