from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Audit Log Model
# =====================================

class AuditLog(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "audit_logs"

    # =================================
    # Columns
    # =====================================

    audit_log_id = db.Column(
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

    action = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    entity_type = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    entity_id = db.Column(
        db.Integer,
        nullable=True,
        index=True
    )

    old_values = db.Column(
        db.JSON,
        nullable=True
    )

    new_values = db.Column(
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

    request_id = db.Column(
        db.String(255),
        nullable=True,
        index=True
    )

    severity = db.Column(
        db.String(20),
        default="INFO",
        nullable=False,
        index=True
    )

    status = db.Column(
        db.String(20),
        default="SUCCESS",
        nullable=False,
        index=True
    )

    # created_at provided by TimestampMixin (removed duplicate)

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(
        "Organization",
        backref="audit_logs",
        lazy=True
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_success(self):
        return (
            self.status == "SUCCESS"
        )

    @property
    def is_failed(self):
        return (
            self.status == "FAILED"
        )

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "audit_log_id": self.audit_log_id,
            "organization_id": self.organization_id,
            "actor_id": self.actor_id,
            "actor_role": self.actor_role,
            "action": self.action,
            "entity_type": self.entity_type,
            "entity_id": self.entity_id,
            "old_values": self.old_values,
            "new_values": self.new_values,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "request_id": self.request_id,
            "severity": self.severity,
            "status": self.status,
            "is_success": self.is_success,
            "is_failed": self.is_failed,
            "created_at": self.created_at  # From TimestampMixin
        }