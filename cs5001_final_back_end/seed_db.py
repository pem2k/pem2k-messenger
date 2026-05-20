"""
Database seeding script for test data.

Populates database with sample users and messages for development and
demonstration purposes. Clears existing data before seeding to ensure
clean state. Creates three test users (alice, bob, charlie) with sample
conversation history.
"""

from app import create_app, db
from app.models.db_models import User, Message
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    # Clear existing data
    Message.query.delete()
    User.query.delete()
    db.session.commit()

    # Create 3 test users (password for all: "password123")
    alice = User(
        username='alice',
        password_hash=generate_password_hash('password123')
    )
    bob = User(
        username='bob',
        password_hash=generate_password_hash('password123')
    )
    charlie = User(
        username='charlie',
        password_hash=generate_password_hash('password123')
    )

    db.session.add_all([alice, bob, charlie])
    db.session.commit()

    # Create messages between them
    messages = [
        Message(sender_id=alice.id, recipient_id=bob.id,
                text="Hey Bob! How's it going?"),
        Message(sender_id=bob.id, recipient_id=alice.id,
                text="Great Alice! Working on the project."),
        Message(sender_id=alice.id, recipient_id=charlie.id,
                text="Charlie, did you see the latest update?"),
        Message(sender_id=charlie.id, recipient_id=alice.id,
                text="Yes! Looks awesome."),
        Message(sender_id=bob.id, recipient_id=charlie.id,
                text="Want to collaborate on this?"),
        Message(sender_id=charlie.id, recipient_id=bob.id,
                text="Absolutely! Let's do it."),
        Message(sender_id=charlie.id, recipient_id=alice.id,
                text="Thanks for the help earlier!"),
        Message(sender_id=alice.id, recipient_id=bob.id,
                text="Did you finish the assignment?"),
    ]

    db.session.add_all(messages)
    db.session.commit()

    print("✅ Database seeded!")
    print(f"Created {User.query.count()} users")
    print(f"Created {Message.query.count()} messages")
    print("\nTest credentials (all users):")
    print("Password: password123")
