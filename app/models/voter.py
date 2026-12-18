from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from app.extensions import db
from app.models.mixins import TimestampMixin, OrganizationMixin, ActiveStatusMixin, SerializerMixin


# =====================================
# Voter Model
# =====================================

class Voter(db.Model, TimestampMixin, OrganizationMixin, ActiveStatusMixin, SerializerMixin):

    __tablename__ = "voters"

    # =================================
    # Columns
    # =====================================

    voter_id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.user_id"
        ),
        nullable=True,
        unique=True,
        index=True
    )

    # organization_id provided by OrganizationMixin

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    # is_active provided by ActiveStatusMixin

    is_verified = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    password_change_required = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    last_login_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # created_at, updated_at provided by TimestampMixin

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(
        "Organization",
        backref="voters",
        lazy=True
    )

    user = db.relationship(
        "User",
        back_populates="voter",
        lazy=True
    )

    candidate_profile = db.relationship(
        "Candidate",
        back_populates="voter",
        uselist=False,
        lazy=True
    )

    poll_voters = db.relationship(
        "PollVoter",
        back_populates="voter",
        lazy=True,
        cascade="all, delete-orphan"
    )

    votes = db.relationship(
        "Vote",
        back_populates="voter",
        lazy=True,
        cascade="all, delete-orphan"
    )

    notifications = db.relationship(
        "Notification",
        back_populates="voter",
        lazy=True,
        cascade="all, delete-orphan"
    )

    refresh_tokens = db.relationship(
        "RefreshToken",
        back_populates="voter",
        lazy=True,
        cascade="all, delete-orphan"
    )

    sessions = db.relationship(
        "UserSession",
        backref="voter",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # =================================
    # Password Methods
    # =====================================

    def set_password(
        self,
        password
    ):
        self.password_hash = (
            generate_password_hash(password)
        )

    def check_password(
        self,
        password
    ):
        return check_password_hash(
            self.password_hash,
            password
        )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def total_votes_casted(self):
        return len(self.votes)

    @property
    def is_candidate(self):
        return (
            self.candidate_profile is not None
        )

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "voter_id": self.voter_id,
            "user_id": self.user_id,
            "organization_id": self.organization_id,
            "name": self.name,
            "email": self.email,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "password_change_required": self.password_change_required,
            "last_login_at": self.last_login_at,
            "is_candidate": self.is_candidate,
            "total_votes_casted": self.total_votes_casted,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }