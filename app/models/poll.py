from datetime import UTC, datetime

from app.extensions import db
from app.models.mixins import TimestampMixin, OrganizationMixin, SoftDeleteMixin, SerializerMixin
from app.models.enum import PollStatus  # Import from enum.py instead


# =====================================
# Poll Model
# =====================================

class Poll(db.Model, TimestampMixin, OrganizationMixin, SoftDeleteMixin, SerializerMixin):

    __tablename__ = "polls"

    # =================================
    # Columns
    # =====================================

    poll_id = db.Column(
        db.Integer,
        primary_key=True
    )

    # organization_id provided by OrganizationMixin

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default=PollStatus.CREATED.value,
        index=True
    )

    result_declared = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    start_time = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    end_time = db.Column(
        db.DateTime,
        nullable=True,
        index=True
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey(
            "admins.admin_id"
        ),
        nullable=False,
        index=True
    )

    # is_deleted provided by SoftDeleteMixin
    # created_at, updated_at provided by TimestampMixin

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(
        "Organization",
        backref="polls",
        lazy=True
    )

    candidates = db.relationship(
        "Candidate",
        back_populates="poll",
        lazy=True,
        cascade="all, delete-orphan"
    )

    poll_voters = db.relationship(
        "PollVoter",
        back_populates="poll",
        lazy=True,
        cascade="all, delete-orphan"
    )

    votes = db.relationship(
        "Vote",
        back_populates="poll",
        lazy=True,
        cascade="all, delete-orphan"
    )

    parties = db.relationship(
        "Party",
        backref="poll",
        lazy=True,
        cascade="all, delete-orphan"
    )

    results = db.relationship(
        "VoteResult",
        backref="poll",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_active(self):
        return self.status == PollStatus.ACTIVE.value

    @property
    def has_started(self):
        if not self.start_time:
            return False
        return datetime.now(UTC).replace(tzinfo=None) >= self.start_time

    @property
    def has_ended(self):
        if not self.end_time:
            return False
        return datetime.now(UTC).replace(tzinfo=None) >= self.end_time

    @property
    def total_votes(self):
        return len(self.votes)

    @property
    def total_candidates(self):
        return len(self.candidates)

    @property
    def total_voters(self):
        return len(self.poll_voters)

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "poll_id": self.poll_id,
            "organization_id": self.organization_id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "result_declared": self.result_declared,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "is_active": self.is_active,
            "total_votes": self.total_votes,
            "total_candidates": self.total_candidates,
            "total_voters": self.total_voters,
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }