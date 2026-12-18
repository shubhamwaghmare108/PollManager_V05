
from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Scheduled Task Model
# =====================================

class ScheduledTask(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "scheduled_tasks"


    # =================================
    # Columns
    # =====================================

    scheduled_task_id = db.Column(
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

    task_name = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    task_type = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    cron_expression = db.Column(
        db.String(100),
        nullable=True
    )

    interval_seconds = db.Column(
        db.Integer,
        nullable=True
    )

    payload = db.Column(
        db.JSON,
        nullable=True
    )

    status = db.Column(
        db.String(20),
        default="ACTIVE",
        nullable=False,
        index=True
    )

    last_run_at = db.Column(
        db.DateTime,
        nullable=True
    )

    next_run_at = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    last_success_at = db.Column(
        db.DateTime,
        nullable=True
    )

    last_failure_at = db.Column(
        db.DateTime,
        nullable=True
    )

    total_runs = db.Column(
        db.Integer,
        default=0
    )

    total_failures = db.Column(
        db.Integer,
        default=0
    )

    last_error = db.Column(
        db.Text,
        nullable=True
    )

    created_by = db.Column(
        db.Integer,
        nullable=True
    )

    is_enabled = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )


    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(

        "Organization",

        backref="scheduled_tasks",

        lazy=True
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_active(self):

        return (
            self.is_enabled
        ) and (
            self.status == "ACTIVE"
        )


    # =================================
    # Helper Methods
    # =====================================

    def mark_success(self):

        self.total_runs += 1

        self.last_run_at = (
            db.func.now()
        )

        self.last_success_at = (
            db.func.now()
        )


    def mark_failed(

        self,

        error_message
    ):

        self.total_runs += 1

        self.total_failures += 1

        self.last_run_at = (
            db.func.now()
        )

        self.last_failure_at = (
            db.func.now()
        )

        self.last_error = (
            error_message
        )


    def disable(self):

        self.is_enabled = False


    def enable(self):

        self.is_enabled = True


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "scheduled_task_id": (
                self.scheduled_task_id
            ),

            "organization_id": (
                self.organization_id
            ),

            "task_name": (
                self.task_name
            ),

            "task_type": (
                self.task_type
            ),

            "cron_expression": (
                self.cron_expression
            ),

            "interval_seconds": (
                self.interval_seconds
            ),

            "payload": (
                self.payload
            ),

            "status": (
                self.status
            ),

            "last_run_at": (
                self.last_run_at
            ),

            "next_run_at": (
                self.next_run_at
            ),

            "last_success_at": (
                self.last_success_at
            ),

            "last_failure_at": (
                self.last_failure_at
            ),

            "total_runs": (
                self.total_runs
            ),

            "total_failures": (
                self.total_failures
            ),

            "last_error": (
                self.last_error
            ),

            "created_by": (
                self.created_by
            ),

            "is_enabled": (
                self.is_enabled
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