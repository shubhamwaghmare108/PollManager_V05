
from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Email Log Model
# =====================================

class EmailLog(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "email_logs"


    # =================================
    # Columns
    # =====================================

    email_log_id = db.Column(
        db.Integer,
        primary_key=True
    )

    recipient_email = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    subject = db.Column(
        db.String(255),
        nullable=False
    )

    body = db.Column(
        db.Text,
        nullable=True
    )

    email_type = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="PENDING",
        index=True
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

    provider_message_id = db.Column(
        db.String(255),
        nullable=True
    )

    provider_response = db.Column(
        db.Text,
        nullable=True
    )

    last_error = db.Column(
        db.Text,
        nullable=True
    )

    sent_at = db.Column(
        db.DateTime,
        nullable=True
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
    def is_sent(self):

        return (
            self.status == "SENT"
        )


    @property
    def is_failed(self):

        return (
            self.status == "FAILED"
        )


    # =================================
    # Helper Methods
    # =====================================

    def mark_sent(

        self,

        provider_message_id=None
    ):

        self.status = "SENT"

        self.sent_at = db.func.now()

        self.provider_message_id = (
            provider_message_id
        )


    def mark_failed(

        self,

        error_message
    ):

        self.retry_count += 1

        self.last_error = error_message

        if self.retry_count >= self.max_retries:

            self.status = "FAILED"

        else:

            self.status = "RETRYING"


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "email_log_id": (
                self.email_log_id
            ),

            "recipient_email": (
                self.recipient_email
            ),

            "subject": self.subject,

            "email_type": (
                self.email_type
            ),

            "status": self.status,

            "retry_count": (
                self.retry_count
            ),

            "max_retries": (
                self.max_retries
            ),

            "can_retry": (
                self.can_retry
            ),

            "is_sent": (
                self.is_sent
            ),

            "is_failed": (
                self.is_failed
            ),

            "next_retry_at": (
                self.next_retry_at
            ),

            "provider_message_id": (
                self.provider_message_id
            ),

            "provider_response": (
                self.provider_response
            ),

            "last_error": (
                self.last_error
            ),

            "sent_at": (
                self.sent_at
            ),

            "created_at": (
                self.created_at
            ),

            "updated_at": (
                self.updated_at
            )
        }
