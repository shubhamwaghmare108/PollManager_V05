
from datetime import datetime, timedelta

from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Webhook Log Model
# =====================================

class WebhookLog(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "webhook_logs"


    # =================================
    # Columns
    # =====================================

    webhook_log_id = db.Column(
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

    event_name = db.Column(
        db.String(150),
        nullable=False,
        index=True
    )

    webhook_url = db.Column(
        db.String(500),
        nullable=False
    )

    request_method = db.Column(
        db.String(10),
        default="POST",
        nullable=False
    )

    request_headers = db.Column(
        db.JSON,
        nullable=True
    )

    request_payload = db.Column(
        db.JSON,
        nullable=True
    )

    response_status = db.Column(
        db.Integer,
        nullable=True,
        index=True
    )

    response_body = db.Column(
        db.Text,
        nullable=True
    )

    retry_count = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )

    max_retries = db.Column(
        db.Integer,
        default=3,
        nullable=False
    )

    next_retry_at = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    status = db.Column(
        db.String(20),
        default="PENDING",
        nullable=False,
        index=True
    )

    last_error = db.Column(
        db.Text,
        nullable=True
    )

    delivered_at = db.Column(
        db.DateTime,
        nullable=True
    )


    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(

        "Organization",

        backref="webhook_logs",

        lazy=True
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def can_retry(self):

        return (
            self.retry_count <
            self.max_retries
        )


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
    # Helper Methods
    # =====================================

    def mark_success(self):

        self.status = "SUCCESS"

        self.delivered_at = (
            db.func.now()
        )


    def mark_failed(

        self,

        error_message
    ):

        self.retry_count += 1

        self.last_error = error_message

        if self.retry_count >= self.max_retries:

            self.status = "FAILED"

            self.next_retry_at = None

        else:

            self.status = "RETRYING"

            self.next_retry_at = datetime.utcnow() + timedelta(
                seconds=60 * self.retry_count
            )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "webhook_log_id": (
                self.webhook_log_id
            ),

            "organization_id": (
                self.organization_id
            ),

            "event_name": (
                self.event_name
            ),

            "webhook_url": (
                self.webhook_url
            ),

            "request_method": (
                self.request_method
            ),

            "request_headers": (
                self.request_headers
            ),

            "request_payload": (
                self.request_payload
            ),

            "response_status": (
                self.response_status
            ),

            "response_body": (
                self.response_body
            ),

            "retry_count": (
                self.retry_count
            ),

            "max_retries": (
                self.max_retries
            ),

            "next_retry_at": (
                self.next_retry_at
            ),

            "status": (
                self.status
            ),

            "last_error": (
                self.last_error
            ),

            "delivered_at": (
                self.delivered_at
            ),

            "created_at": (
                self.created_at
            )
        }