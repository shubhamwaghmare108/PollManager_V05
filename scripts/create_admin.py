import sys
import os

sys.path.append(
    os.path.dirname(
        os.path.dirname(__file__)
    )
)

from app import create_app

from app.extensions import db

from app.models.admin import (
    Admin
)


# =====================================
# Create Flask App
# =====================================

app = create_app()


# =====================================
# Create Admin Script
# =====================================

with app.app_context():

    print("=" * 50)

    print("Create Admin User")

    print("=" * 50)


    username = input(
        "Enter username: "
    ).strip()

    password = input(
        "Enter password: "
    ).strip()


    # =================================
    # Check Existing Admin
    # =================================

    existing_admin = (
        Admin.query.filter_by(
            username=username
        ).first()
    )


    if existing_admin:

        print(
            "Admin already exists"
        )

    else:

        admin = Admin(
            username=username
        )

        admin.set_password(
            password
        )


        db.session.add(admin)

        db.session.commit()


        print("=" * 50)

        print(
            "Admin created successfully"
        )

        print("=" * 50)