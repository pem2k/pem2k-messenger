"""
SQLAlchemy database models for messaging application.

Defines User and Message models with relationships for tracking message
sender/recipient. Uses SQLAlchemy ORM for database operations and includes
foreign key constraints to maintain referential integrity.
"""

from app import db
from datetime import datetime


class User(db.Model):
    """
    Description:
        User account for the messaging system.

    Attributes:
        id (int): Primary key
        username (str): Unique username, max 80 chars
        password_hash (str): Bcrypt hashed password, max 200 chars
        created_at (datetime): Account creation timestamp

    Relationships:
        sent_messages: Messages sent by this user, creates 'sender' backref
        received_messages: Messages received by this user, creates 'recipient' backref
    """

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sent_messages = db.relationship(
        'Message', foreign_keys='Message.sender_id', backref='sender', lazy=True)
    received_messages = db.relationship(
        'Message', foreign_keys='Message.recipient_id', backref='recipient', lazy=True)


class Message(db.Model):
    """
    Description:
        Message sent between users.

    Attributes:
        id (int): Primary key
        sender_id (int): Foreign key to User.id who sent the message
        recipient_id (int): Foreign key to User.id who receives the message
        text (str): Message content
        timestamp (datetime): When message was sent

    Relationships:
        sender: Access via message.sender (backref from User.sent_messages)
        recipient: Access via message.recipient (backref from User.received_messages)
    """
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(
        db.Integer, db.ForeignKey('user.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
