from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import SerializerMixin, TimestampMixin


# =====================================
# User Session Model
# =====================================

class UserSession(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "user_sessions"


    # =================================
    # Columns
    # =====================================

    session_id = db.Column(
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

    jwt_jti = db.Column(
        db.String(255),
        nullable=False,
        unique=True,
        index=True
    )

    refresh_token_jti = db.Column(
        db.String(255),
        nullable=True,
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

    device_info = db.Column(
        db.Text,
        nullable=True
    )

    location = db.Column(
        db.String(255),
        nullable=True
    )

    login_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    last_activity_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    revoked_at = db.Column(
        db.DateTime,
        nullable=True
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )


    # =================================
    # Relationships
    # =====================================

    user = db.relationship(

        "User",

        back_populates="sessions",

        lazy=True
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_expired(self):

        if not self.expires_at:
            return False

        return datetime.now(UTC).replace(tzinfo=None) >= self.expires_at

    @property
    def is_valid(self):

        return (
            self.is_active
        ) and (
            not self.is_expired
        )

    @property
    def owner_id(self):

        return self.user_id or self.voter_id


    # =================================
    # Helper Methods
    # =====================================

    def revoke(self):

        self.is_active = False

        self.revoked_at = db.func.now()


    def update_activity(self):

        self.last_activity_at = (
            db.func.now()
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "session_id": (
                self.session_id
            ),

            "voter_id": (
                self.voter_id
            ),

            "user_id": (
                self.user_id
            ),

            "jwt_jti": (
                self.jwt_jti
            ),

            "refresh_token_jti": (
                self.refresh_token_jti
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

            "login_at": (
                self.login_at
            ),

            "last_activity_at": (
                self.last_activity_at
            ),

            "expires_at": (
                self.expires_at
            ),

            "revoked_at": (
                self.revoked_at
            ),

            "is_active": (
                self.is_active
            ),

            "is_expired": (
                self.is_expired
            ),

            "is_valid": (
                self.is_valid
            )
        }
