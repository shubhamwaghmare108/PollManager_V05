from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Notification Model
# =====================================

class Notification(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "notifications"

    # =================================
    # Columns
    # =====================================

    notification_id = db.Column(
        db.Integer,
        primary_key=True
    )

    voter_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "voters.voter_id"
        ),
        nullable=False,
        index=True
    )

    title = db.Column(
        db.String(255),
        nullable=False
    )

    message = db.Column(
        db.Text,
        nullable=False
    )

    notification_type = db.Column(
        db.String(50),
        nullable=False,
        default="GENERAL",
        index=True
    )

    priority = db.Column(
        db.String(20),
        nullable=False,
        default="NORMAL",
        index=True
    )

    is_read = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    read_at = db.Column(
        db.DateTime,
        nullable=True
    )

    action_url = db.Column(
        db.String(500),
        nullable=True
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=True
    )

    voter = db.relationship(
        "Voter",
        back_populates="notifications",
        lazy=True
    )

    # created_at provided by TimestampMixin (removed duplicate)
    # updated_at provided by TimestampMixin

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_expired(self):
        if not self.expires_at:
            return False
        return datetime.now(UTC).replace(tzinfo=None) >= self.expires_at

    # =================================
    # Helper Methods
    # =====================================

    def mark_as_read(self):
        self.is_read = True
        self.read_at = db.func.now()

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "notification_id": self.notification_id,
            "voter_id": self.voter_id,
            "title": self.title,
            "message": self.message,
            "notification_type": self.notification_type,
            "priority": self.priority,
            "is_read": self.is_read,
            "read_at": self.read_at,
            "action_url": self.action_url,
            "expires_at": self.expires_at,
            "is_expired": self.is_expired,
            "created_at": self.created_at,  # From TimestampMixin
            "updated_at": self.updated_at   # From TimestampMixin
        }