from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Activity Log Model
# =====================================

class ActivityLog(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "activity_logs"

    # =================================
    # Columns
    # =====================================

    activity_log_id = db.Column(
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

    actor_id = db.Column(
        db.Integer,
        nullable=False,
        index=True
    )

    actor_role = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )

    activity_type = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    activity_description = db.Column(
        db.Text,
        nullable=True
    )

    entity_type = db.Column(
        db.String(100),
        nullable=True,
        index=True
    )

    entity_id = db.Column(
        db.Integer,
        nullable=True,
        index=True
    )

    metadata_ = db.Column(
        "metadata",
        db.JSON,
        nullable=True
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

    # REMOVED duplicate created_at - now provided by TimestampMixin

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(
        "Organization",
        backref="activity_logs",
        lazy=True
    )

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "activity_log_id": self.activity_log_id,
            "organization_id": self.organization_id,
            "actor_id": self.actor_id,
            "actor_role": self.actor_role,
            "activity_type": self.activity_type,
            "activity_description": self.activity_description,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "metadata": self.metadata_,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "device_info": self.device_info,
            "location": self.location,
            "created_at": self.created_at  # Now from TimestampMixin
        }