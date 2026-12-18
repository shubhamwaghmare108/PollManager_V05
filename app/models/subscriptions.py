
from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, OrganizationMixin, SerializerMixin


# =====================================
# Subscription Model
# =====================================

class Subscription(db.Model, TimestampMixin, OrganizationMixin, SerializerMixin):

    __tablename__ = "subscriptions"


    # =================================
    # Columns
    # =====================================

    subscription_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # organization_id provided by OrganizationMixin

    plan_name = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    billing_cycle = db.Column(
        db.String(20),
        nullable=False,
        default="MONTHLY"
    )

    amount = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    currency = db.Column(
        db.String(10),
        default="USD",
        nullable=False
    )

    max_admins = db.Column(
        db.Integer,
        default=1
    )

    max_voters = db.Column(
        db.Integer,
        default=100
    )

    max_polls = db.Column(
        db.Integer,
        default=5
    )

    max_storage_mb = db.Column(
        db.Integer,
        default=100
    )

    features = db.Column(
        db.JSON,
        nullable=True
    )

    status = db.Column(
        db.String(20),
        default="ACTIVE",
        nullable=False,
        index=True
    )

    starts_at = db.Column(
        db.DateTime,
        nullable=False
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=False,
        index=True
    )

    cancelled_at = db.Column(
        db.DateTime,
        nullable=True
    )

    auto_renew = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    payment_provider = db.Column(
        db.String(100),
        nullable=True
    )

    provider_subscription_id = db.Column(
        db.String(255),
        nullable=True,
        unique=True,
        index=True
    )

    # created_at, updated_at provided by TimestampMixin


    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(

        "Organization",

        backref="subscriptions",

        lazy=True
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_active(self):

        return (
            self.status == "ACTIVE"
        )


    @property
    def is_expired(self):

        return datetime.now(UTC).replace(tzinfo=None) >= self.expires_at


    @property
    def days_remaining(self):

        if self.is_expired:
            return 0

        return (
            self.expires_at -
            datetime.now(UTC).replace(tzinfo=None)
        ).days


    # =================================
    # Helper Methods
    # =====================================

    def cancel(self):

        self.status = "CANCELLED"

        self.cancelled_at = (
            db.func.now()
        )


    def renew(

        self,

        new_expiry
    ):

        self.status = "ACTIVE"

        self.expires_at = (
            new_expiry
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        data = {
            "subscription_id": self.subscription_id,
            "organization_id": self.organization_id,
            "plan_name": self.plan_name,
            "billing_cycle": self.billing_cycle,
            "amount": float(self.amount),
            "currency": self.currency,
            "max_admins": self.max_admins,
            "max_voters": self.max_voters,
            "max_polls": self.max_polls,
            "max_storage_mb": self.max_storage_mb,
            "features": self.features,
            "status": self.status,
            "starts_at": self.starts_at,
            "expires_at": self.expires_at,
            "cancelled_at": self.cancelled_at,
            "auto_renew": self.auto_renew,
            "payment_provider": self.payment_provider,
            "provider_subscription_id": self.provider_subscription_id,
            "is_active": self.is_active,
            "is_expired": self.is_expired,
            "days_remaining": self.days_remaining,
        }
        data.update(self.serialize_common_fields())
        return data
