"""
Authentication routes for user registration, login, and logout.

Provides endpoints for user account management including registration with
password hashing, session-based authentication, and logout. All input is
validated using Pydantic models before processing.
"""

from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from pydantic import ValidationError
from ..models.db_models import User
from ..models.pydantic_models import UserCreate, UserResponse, UserLogin
from .auth_wrapper import login_required
from .. import db

bp = Blueprint('auth', __name__, url_prefix='/api')


@bp.route('/register', methods=['POST'])
def register():
    """
    Description:
        Create a new user account.

        Expects JSON body with username and password. Validates input using Pydantic,
        checks for duplicate username, hashes password, and stores new user in database.

    Arguments:
        None (receives JSON via request body)

    Returns:
        tuple: (JSON response, HTTP status code)
            - 201: User created successfully with user data
            - 400: Validation failed (invalid username/password format)
            - 409: Username already exists
            - 500: Database or server error

    Request Body:
        username (str): Desired username (validated by UserCreate model)
        password (str): Plain text password (hashed before storage)

    Response Body (success):
        {
            'message': 'User created successfully',
            'user': {
                'id': int,
                'username': str,
                'created_at': str
            }
        }
    """

    try:
        # Pydantic validates and cleans input data
        validated_data = UserCreate(**request.get_json())

        # Check if user already exists
        existing_user = User.query.filter_by(
            username=validated_data.username).first()
        if existing_user:
            return jsonify({'error': 'Username already exists'}), 409

        # Create new user with hashed password
        new_user = User(
            username=validated_data.username.strip(),
            password_hash=generate_password_hash(validated_data.password)
        )

        # Save to database
        db.session.add(new_user)
        db.session.commit()

        # Validate and format response
        response_data = UserResponse.model_validate(new_user)

        return jsonify({
            'message': 'User created successfully',
            'user': response_data.model_dump()
        }), 201

    except ValidationError as exception:
        return jsonify({
            'error': 'Validation failed',
            'details': exception.errors()
        }), 400

    except Exception as exception:
        db.session.rollback()
        return jsonify({'error': str(exception)}), 500


@bp.route('/login', methods=['POST'])
def login():
    """
    Description:
        Authenticate user and create session.

        Validates credentials using Pydantic, verifies username and password against
        database, and creates session with user_id if authentication successful.

    Arguments:
        None (receives JSON via request body)

    Returns:
        tuple: (JSON response, HTTP status code)
            - 200: Login successful with user data
            - 400: Validation failed (missing/invalid fields)
            - 401: Invalid username or password
            - 500: Server error

    Request Body:
        username (str): User's username
        password (str): User's plain text password

    Response Body (success):
        {
            'message': 'Login successful',
            'user': {
                'id': int,
                'username': str,
                'created_at': str
            }
        }
    """
    try:
        # Validate input
        credentials = UserLogin(**request.get_json())

        # Find user in database
        user = User.query.filter_by(username=credentials.username).first()

        # Check if user exists and password is correct
        if not user or not check_password_hash(user.password_hash, credentials.password):
            return jsonify({'error': 'Invalid username or password'}), 401

        # Create session
        session['user_id'] = user.id

        # Validate and return response
        response = UserResponse.model_validate(user)
        return jsonify({
            'message': 'Login successful',
            'user': response.model_dump()
        }), 200

    except ValidationError as exception:
        # Handles missing/invalid fields automatically
        return jsonify({
            'error': 'Validation failed',
            'details': exception.errors()
        }), 400

    except Exception as exception:
        # Catches any other errors
        return jsonify({'error': str(exception)}), 500


@bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """
    Description:
        Log out current user by clearing session.

    Arguments:
        None

    Returns:
        tuple: (JSON response, HTTP status code)
            - 200: Logout successful
            - 401: Not logged in (from @login_required decorator)
    """

    # Remove user_id from session
    session.pop('user_id', None)

    return jsonify({'message': 'Logout successful'}), 200
