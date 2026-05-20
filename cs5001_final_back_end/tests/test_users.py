import pytest
from app.models.db_models import User
from app import db
from werkzeug.security import generate_password_hash


class TestGetUsers:
    """Tests for /api/users endpoint"""

    def test_get_users_success(self, authenticated_client, test_user):
        """Test getting user list successfully"""
        response = authenticated_client.get('/api/users')

        assert response.status_code == 200
        data = response.get_json()
        assert 'users' in data
        assert isinstance(data['users'], list)

    def test_get_users_excludes_current_user(self, authenticated_client, test_user, multiple_users):
        """Test that current user is excluded from results"""
        response = authenticated_client.get('/api/users')

        assert response.status_code == 200
        data = response.get_json()

        # Get all usernames from response
        usernames = [user['username'] for user in data['users']]

        # Current user should NOT be in the list
        assert test_user['username'] not in usernames

    def test_get_users_returns_multiple_users(self, authenticated_client, multiple_users):
        """Test that all other users are returned"""
        response = authenticated_client.get('/api/users')

        assert response.status_code == 200
        data = response.get_json()

        # Should have at least 3 users (alice, bob, charlie)
        # Plus testuser from authenticated_client, but testuser is excluded
        assert len(data['users']) >= 3

        # Verify structure of returned users
        for user in data['users']:
            assert 'id' in user
            assert 'username' in user
            assert 'password' not in user
            assert 'password_hash' not in user

    def test_get_users_only_current_user_exists(self, authenticated_client):
        """Test when only the authenticated user exists in database"""
        response = authenticated_client.get('/api/users')

        assert response.status_code == 200
        data = response.get_json()

        # Should return empty list since current user is excluded
        assert data['users'] == []

    def test_get_users_not_authenticated(self, client):
        """Test that unauthenticated request returns 401"""
        response = client.get('/api/users')

        assert response.status_code == 401
        data = response.get_json()
        assert 'error' in data

    def test_get_users_correct_format(self, authenticated_client, multiple_users):
        """Test that returned users have correct format"""
        response = authenticated_client.get('/api/users')

        assert response.status_code == 200
        data = response.get_json()

        # Check each user has only id and username
        for user in data['users']:
            assert len(user) == 2  # Only id and username
            assert isinstance(user['id'], int)
            assert isinstance(user['username'], str)
