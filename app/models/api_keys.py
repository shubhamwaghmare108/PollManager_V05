import secrets
from datetime import UTC, datetime

from app.extensions import db

from app.models.mixins import TimestampMixin, SerializerMixin

# =====================================
# API Key Model
# =====================================
class APIKey(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "api_keys"


    # =================================
    # Columns
    # =====================================

    api_key_id = db.Column(
        db.Integer,
        primary_key=True
    )

    organization_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "organizations.organization_id"
        ),
        nullable=False,
        index=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    api_key = db.Column(
        db.String(255),
        nullable=False,
        unique=True,
        index=True
    )

    api_secret = db.Column(
        db.String(255),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    scopes = db.Column(
        db.JSON,
        nullable=True
    )

    last_used_at = db.Column(
        db.DateTime,
        nullable=True
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey(
            "admins.admin_id"
        ),
        nullable=False
    )


    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(

        "Organization",

        backref="api_keys",

        lazy=True
    )

    admin = db.relationship(

        "Admin",

        foreign_keys=[created_by],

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


    # =================================
    # Helper Methods
    # =====================================

    @staticmethod
    def generate_api_key():

        return secrets.token_hex(32)


    @staticmethod
    def generate_api_secret():

        return secrets.token_hex(64)


    def revoke(self):

        self.is_active = False


    def update_last_used(self):

        self.last_used_at = (
            db.func.now()
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "api_key_id": (
                self.api_key_id
            ),

            "organization_id": (
                self.organization_id
            ),

            "name": (
                self.name
            ),

            "description": (
                self.description
            ),

            "scopes": (
                self.scopes
            ),

            "last_used_at": (
                self.last_used_at
            ),

            "expires_at": (
                self.expires_at
            ),

            "is_active": (
                self.is_active
            ),

            "is_expired": (
                self.is_expired
            ),

            "is_valid": (
                self.is_valid
            ),

            "created_by": (
                self.created_by
            ),

            "created_at": (
                self.created_at
            )

        }
