from flask_sqlalchemy import (
    SQLAlchemy
)

from flask_jwt_extended import (
    JWTManager
)

try:

    from flask_mail import (
        Mail
    )

except ImportError:

    Mail = None


# =====================================
# Database Extension
# =====================================

db = SQLAlchemy()


# =====================================
# JWT Extension
# =====================================

jwt = JWTManager()


# =====================================
# Mail Extension
# =====================================

mail = (
    Mail()
    if Mail
    else None
)
