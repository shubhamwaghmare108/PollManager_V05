from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Refresh Token Model
# =====================================

class RefreshToken(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "refresh_tokens"

    # =================================
    # Columns
    # =====================================

    refresh_token_id = db.Column(
        db.Integer,
        primary_key=True
    )

    voter_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "voters.voter_id"
        ),
        nullable=True,
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.user_id"
        ),
        nullable=True,
        index=True
    )

    jti = db.Column(
        db.String(255),
        nullable=False,
        unique=True,
        index=True
    )

    token_family = db.Column(
        db.String(255),
        nullable=True,
        index=True
    )

    is_revoked = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    revoked_at = db.Column(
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

    user_agent = db.Column(
        db.Text,
        nullable=True
    )

    # created_at provided by TimestampMixin

    # =================================
    # Relationships
    # =====================================

    user = db.relationship(
        "User",
        back_populates="refresh_tokens",
        lazy=True
    )

    voter = db.relationship(
        "Voter",
        back_populates="refresh_tokens",
        lazy=True
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_expired(self):
        return datetime.now(UTC).replace(tzinfo=None) >= self.expires_at

    @property
    def is_active(self):
        return (
            not self.is_revoked
        ) and (
            not self.is_expired
        )

    # =================================
    # Helper Methods
    # =====================================

    def revoke(self):
        self.is_revoked = True
        self.revoked_at = db.func.now()

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "refresh_token_id": self.refresh_token_id,
            "user_id": self.user_id,
            "voter_id": self.voter_id,
            "jti": self.jti,
            "token_family": self.token_family,
            "is_revoked": self.is_revoked,
            "revoked_at": self.revoked_at,
            "expires_at": self.expires_at,
            "is_expired": self.is_expired,
            "is_active": self.is_active,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "created_at": self.created_at
        }