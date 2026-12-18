
from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Feature Flag Model
# =====================================

class FeatureFlag(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "feature_flags"


    # =================================
    # Columns
    # =====================================

    feature_flag_id = db.Column(
        db.Integer,
        primary_key=True
    )

    organization_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "organizations.organization_id"
        ),
        nullable=True,
        index=True
    )

    feature_name = db.Column(
        db.String(150),
        nullable=False,
        index=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    is_enabled = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    rollout_percentage = db.Column(
        db.Integer,
        default=100,
        nullable=False
    )

    environment = db.Column(
        db.String(50),
        default="PRODUCTION",
        nullable=False,
        index=True
    )

    enabled_by = db.Column(
        db.Integer,
        nullable=True
    )

    enabled_at = db.Column(
        db.DateTime,
        nullable=True
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=True
    )

    metadata_ = db.Column(
        "metadata",
        db.JSON,
        nullable=True
    )


    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "organization_id",

            "feature_name",

            "environment",

            name="unique_feature_flag"
        ),

    )


    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(

        "Organization",

        backref="feature_flags",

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
    def is_active(self):

        return (
            self.is_enabled
        ) and (
            not self.is_expired
        )


    # =================================
    # Helper Methods
    # =====================================

    def enable(

        self,

        enabled_by=None
    ):

        self.is_enabled = True

        self.enabled_by = enabled_by

        self.enabled_at = (
            db.func.now()
        )


    def disable(self):

        self.is_enabled = False


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "feature_flag_id": (
                self.feature_flag_id
            ),

            "organization_id": (
                self.organization_id
            ),

            "feature_name": (
                self.feature_name
            ),

            "description": (
                self.description
            ),

            "is_enabled": (
                self.is_enabled
            ),

            "rollout_percentage": (
                self.rollout_percentage
            ),

            "environment": (
                self.environment
            ),

            "enabled_by": (
                self.enabled_by
            ),

            "enabled_at": (
                self.enabled_at
            ),

            "expires_at": (
                self.expires_at
            ),

            "metadata": (
                self.metadata_
            ),

            "is_expired": (
                self.is_expired
            ),

            "is_active": (
                self.is_active
            ),

            "created_at": (
                self.created_at
            ),

            "updated_at": (
                self.updated_at
            )
        }
