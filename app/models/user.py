from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from app.extensions import db
from app.models.mixins import (
    TimestampMixin,
    OrganizationMixin,
    ActiveStatusMixin,
    SerializerMixin
)


# =====================================
# Unified User Model
# =====================================

class User(db.Model, TimestampMixin, OrganizationMixin, ActiveStatusMixin, SerializerMixin):

    __tablename__ = "users"

    user_id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=True,
        index=True
    )

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False,
        index=True
    )

    full_name = db.Column(
        db.String(150),
        nullable=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )

    is_super_admin = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    is_verified = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    password_change_required = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )

    last_login_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # =================================
    # Relationships
    # =====================================

    admin = db.relationship(
        "Admin",
        back_populates="user",
        uselist=False,
        lazy=True
    )

    voter = db.relationship(
        "Voter",
        back_populates="user",
        uselist=False,
        lazy=True
    )

    sessions = db.relationship(
        "UserSession",
        back_populates="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    refresh_tokens = db.relationship(
        "RefreshToken",
        back_populates="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    user_permissions = db.relationship(
        "UserPermission",
        backref="user",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def effective_role(self):
        if self.is_super_admin:
            return "SUPER_ADMIN"
        if self.voter and self.voter.candidate_profile:
            return "CANDIDATE"
        return self.role.upper()

    @property
    def is_candidate(self):
        return (
            self.voter is not None and
            self.voter.candidate_profile is not None
        )

    # =================================
    # Password Methods
    # =====================================

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "organization_id": self.organization_id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role,
            "is_super_admin": self.is_super_admin,
            "is_verified": self.is_verified,
            "password_change_required": self.password_change_required,
            "is_active": self.is_active,
            "last_login_at": self.last_login_at,
            "is_candidate": self.is_candidate,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }

    def to_auth_dict(self):
        return {
            "user_id": self.user_id,
            "organization_id": self.organization_id,
            "email": self.email,
            "role": self.effective_role,
            "is_super_admin": self.is_super_admin,
            "is_candidate": self.is_candidate,
            "candidate_id": (
                self.voter.candidate_profile.candidate_id
                if self.is_candidate else None
            )
        }