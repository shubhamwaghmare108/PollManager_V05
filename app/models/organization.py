
from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, ActiveStatusMixin, SerializerMixin


# =====================================
# Organization Model
# =====================================

class Organization(db.Model, TimestampMixin, ActiveStatusMixin, SerializerMixin):

    __tablename__ = "organizations"


    # =================================
    # Columns
    # =====================================

    organization_id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(150),
        nullable=False,
        unique=True,
        index=True
    )

    slug = db.Column(
        db.String(150),
        nullable=False,
        unique=True,
        index=True
    )

    email = db.Column(
        db.String(255),
        nullable=True,
        unique=True,
        index=True
    )

    phone = db.Column(
        db.String(20),
        nullable=True
    )

    address = db.Column(
        db.Text,
        nullable=True
    )

    logo_url = db.Column(
        db.String(500),
        nullable=True
    )

    website = db.Column(
        db.String(255),
        nullable=True
    )

    # is_active provided by ActiveStatusMixin

    subscription_plan = db.Column(
        db.String(50),
        default="FREE",
        nullable=False
    )

    subscription_expires_at = db.Column(
        db.DateTime,
        nullable=True
    )

    max_voters = db.Column(
        db.Integer,
        default=100
    )

    max_polls = db.Column(
        db.Integer,
        default=5
    )

    # created_at, updated_at provided by TimestampMixin


    # =================================
    # Helper Properties
    # =====================================

    @property
    def total_admins(self):

        return len(self.admins)


    @property
    def total_voters(self):

        return len(self.voters)


    @property
    def total_polls(self):

        return len(self.polls)


    @property
    def is_subscription_active(self):

        if not self.subscription_expires_at:
            return True

        return (
            self.subscription_expires_at >
            datetime.now(UTC).replace(tzinfo=None)
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "organization_id": (
                self.organization_id
            ),

            "name": self.name,

            "slug": self.slug,

            "email": self.email,

            "phone": self.phone,

            "address": self.address,

            "logo_url": self.logo_url,

            "website": self.website,

            "is_active": (
                self.is_active
            ),

            "subscription_plan": (
                self.subscription_plan
            ),

            "subscription_expires_at": (
                self.subscription_expires_at
            ),

            "max_voters": (
                self.max_voters
            ),

            "max_polls": (
                self.max_polls
            ),

            "total_admins": (
                self.total_admins
            ),

            "total_voters": (
                self.total_voters
            ),

            "total_polls": (
                self.total_polls
            ),

            "is_subscription_active": (
                self.is_subscription_active
            ),

            "created_at": (
                self.created_at
            ),

            "updated_at": (
                self.updated_at
            )
        }
