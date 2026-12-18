from app import create_app

from app.extensions import db


# =====================================
# Create Flask App
# =====================================

app = create_app()


# =====================================
# Create Database Tables
# =====================================

with app.app_context():

    db.create_all()

    print("=" * 50)

    print(
        "Database tables created successfully"
    )

    print("=" * 50)