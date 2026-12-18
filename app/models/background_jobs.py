from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Background Job Model
# =====================================

class BackgroundJob(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "background_jobs"

    # =================================
    # Columns
    # =====================================

    background_job_id = db.Column(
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

    job_name = db.Column(
        db.String(255),
        nullable=False,
        index=True
    )

    task_id = db.Column(
        db.String(255),
        nullable=True,
        unique=True,
        index=True
    )

    queue_name = db.Column(
        db.String(100),
        default="default",
        nullable=False,
        index=True
    )

    payload = db.Column(
        db.JSON,
        nullable=True
    )

    result = db.Column(
        db.JSON,
        nullable=True
    )

    status = db.Column(
        db.String(20),
        default="PENDING",
        nullable=False,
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

    progress = db.Column(
        db.Integer,
        default=0
    )

    started_at = db.Column(
        db.DateTime,
        nullable=True
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    failed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    next_retry_at = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    last_error = db.Column(
        db.Text,
        nullable=True
    )

    created_by = db.Column(
        db.Integer,
        nullable=True
    )

    # created_at provided by TimestampMixin (removed duplicate)

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(
        "Organization",
        backref="background_jobs",
        lazy=True
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_completed(self):
        return (
            self.status == "COMPLETED"
        )

    @property
    def is_failed(self):
        return (
            self.status == "FAILED"
        )

    @property
    def can_retry(self):
        return (
            self.retry_count <
            self.max_retries
        )

    # =================================
    # Helper Methods
    # =====================================

    def mark_started(self):
        self.status = "RUNNING"
        self.started_at = db.func.now()

    def mark_completed(
        self,
        result=None
    ):
        self.status = "COMPLETED"
        self.result = result
        self.progress = 100
        self.completed_at = db.func.now()

    def mark_failed(
        self,
        error_message
    ):
        self.retry_count += 1
        self.last_error = error_message
        self.failed_at = db.func.now()
        
        if self.retry_count >= self.max_retries:
            self.status = "FAILED"
        else:
            self.status = "RETRYING"

    def update_progress(
        self,
        progress
    ):
        self.progress = progress

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "background_job_id": self.background_job_id,
            "organization_id": self.organization_id,
            "job_name": self.job_name,
            "task_id": self.task_id,
            "queue_name": self.queue_name,
            "payload": self.payload,
            "result": self.result,
            "status": self.status,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "progress": self.progress,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "failed_at": self.failed_at,
            "next_retry_at": self.next_retry_at,
            "last_error": self.last_error,
            "created_by": self.created_by,
            "is_completed": self.is_completed,
            "is_failed": self.is_failed,
            "can_retry": self.can_retry,
            "created_at": self.created_at  # From TimestampMixin
        }