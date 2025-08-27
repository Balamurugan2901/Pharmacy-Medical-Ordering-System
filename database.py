import os
from flask_sqlalchemy import SQLAlchemy
from your_flask_script import app  # Import your Flask app

db = SQLAlchemy()


def reset_database():
    """Deletes and recreates the database."""
    db_path = "database.db"

    # Delete the database file if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Database deleted.")

    # Recreate the database
    with app.app_context():
        db.create_all()
        print("New database created.")


if __name__ == "__main__":
    reset_database()
