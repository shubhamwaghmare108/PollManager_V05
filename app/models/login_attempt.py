
from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Login Attempt Model
# =====================================

class LoginAttempt(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "login_attempts"


    # =================================
    # Columns
    # =====================================

    login_attempt_id = db.Column(
        db.Integer,
        primary_key=True
    )

    email = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    success = db.Column(
        db.Boolean,
        nullable=False,
        index=True
    )

    failure_reason = db.Column(
        db.String(255),
        nullable=True
    )

    ip_address = db.Column(
        db.String(100),
        nullable=True,
        index=True
    )

    user_agent = db.Column(
        db.Text,
        nullable=True
    )

    device_info = db.Column(
        db.Text,
        nullable=True
    )

    location = db.Column(
        db.String(255),
        nullable=True
    )

    blocked = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    blocked_reason = db.Column(
        db.String(255),
        nullable=True
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_failed(self):

        return not self.success


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "login_attempt_id": (
                self.login_attempt_id
            ),

            "email": (
                self.email
            ),

            "success": (
                self.success
            ),

            "is_failed": (
                self.is_failed
            ),

            "failure_reason": (
                self.failure_reason
            ),

            "ip_address": (
                self.ip_address
            ),

            "user_agent": (
                self.user_agent
            ),

            "device_info": (
                self.device_info
            ),

            "location": (
                self.location
            ),

            "blocked": (
                self.blocked
            ),

            "blocked_reason": (
                self.blocked_reason
            ),

            "attempted_at": (
                self.created_at
            )
        }