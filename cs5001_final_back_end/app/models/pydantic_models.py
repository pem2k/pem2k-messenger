"""
Pydantic validation models for API request/response data.

Defines data validation schemas for user authentication and messaging
operations. Models enforce input constraints (string lengths, required fields)
and provide automatic validation before data reaches route handlers or database.
"""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    """
    Validation model for user registration.

    Enforces minimum username length (3 chars) and password strength
    (8 chars minimum) for new account creation.
    """

    username: str = Field(
        min_length=3,
        max_length=80,
    )
    password: str = Field(
        min_length=8,
        max_length=100
    )


class UserResponse(BaseModel):

    """
    Validation model for user data in API responses.

    Ensures only safe user data (no password hash) is returned to clients.
    Configured to work with SQLAlchemy models via from_attributes.
    """

    id: int
    username: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    """
    Validation model for user login credentials.

    Accepts any non-empty username and password for authentication.
    """
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=100)


class SendMessage(BaseModel):
    """
    Validation model for sending messages via WebSocket.

    Validates recipient username and message content before processing.
    Prevents empty messages and enforces maximum message length.
    """
    to: str = Field(min_length=3)
    text: str = Field(min_length=1, max_length=10000)
