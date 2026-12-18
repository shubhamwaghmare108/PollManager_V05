from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Rate Limit Log Model
# =====================================

class RateLimitLog(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "rate_limit_logs"


    # =================================
    # Columns
    # =====================================

    rate_limit_log_id = db.Column(
        db.Integer,
        primary_key=True
    )

    identifier = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    identifier_type = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )

    endpoint = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    request_method = db.Column(
        db.String(10),
        nullable=False
    )

    ip_address = db.Column(
        db.String(100),
        nullable=True,
        index=True
    )

    user_agent = db.Column(
        db.Text,
        nullable=True
    )

    request_count = db.Column(
        db.Integer,
        default=1,
        nullable=False
    )

    limit_per_minute = db.Column(
        db.Integer,
        nullable=False
    )

    limit_exceeded = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    blocked_until = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_blocked(self):

        if not self.blocked_until:
            return False

        return datetime.now(UTC).replace(tzinfo=None) < self.blocked_until


    # =================================
    # Helper Methods
    # =====================================

    def increment_requests(self):

        self.request_count += 1


    def block_until(

        self,

        blocked_until
    ):

        self.limit_exceeded = True

        self.blocked_until = (
            blocked_until
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "rate_limit_log_id": (
                self.rate_limit_log_id
            ),

            "identifier": (
                self.identifier
            ),

            "identifier_type": (
                self.identifier_type
            ),

            "endpoint": (
                self.endpoint
            ),

            "request_method": (
                self.request_method
            ),

            "ip_address": (
                self.ip_address
            ),

            "request_count": (
                self.request_count
            ),

            "limit_per_minute": (
                self.limit_per_minute
            ),

            "limit_exceeded": (
                self.limit_exceeded
            ),

            "blocked_until": (
                self.blocked_until
            ),

            "is_blocked": (
                self.is_blocked
            ),

            "created_at": (
                self.created_at
            )
        }
