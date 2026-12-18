from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# OTP Model
# =====================================

class OTP(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "otps"

    # =================================
    # Columns
    # =====================================

    otp_id = db.Column(
        db.Integer,
        primary_key=True
    )

    email = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    otp_code = db.Column(
        db.String(10),
        nullable=False
    )

    purpose = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )

    attempt_count = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )

    max_attempts = db.Column(
        db.Integer,
        default=5,
        nullable=False
    )

    is_used = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    used_at = db.Column(
        db.DateTime,
        nullable=True
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=False,
        index=True
    )

    ip_address = db.Column(
        db.String(100),
        nullable=True
    )

    # created_at provided by TimestampMixin (removed duplicate)

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_expired(self):
        return datetime.now(UTC).replace(tzinfo=None) >= self.expires_at

    @property
    def is_valid(self):
        return (
            not self.is_used
        ) and (
            not self.is_expired
        ) and (
            self.attempt_count <
            self.max_attempts
        )

    # =================================
    # Helper Methods
    # =====================================

    def increment_attempts(self):
        self.attempt_count += 1

    def mark_as_used(self):
        self.is_used = True
        self.used_at = db.func.now()

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "otp_id": self.otp_id,
            "email": self.email,
            "purpose": self.purpose,
            "attempt_count": self.attempt_count,
            "max_attempts": self.max_attempts,
            "is_used": self.is_used,
            "used_at": self.used_at,
            "expires_at": self.expires_at,
            "is_expired": self.is_expired,
            "is_valid": self.is_valid,
            "ip_address": self.ip_address,
            "created_at": self.created_at  # From TimestampMixin
        }