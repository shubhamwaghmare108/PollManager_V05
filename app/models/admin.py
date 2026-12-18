
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from app.extensions import db
from app.models.mixins import TimestampMixin, OrganizationMixin, ActiveStatusMixin, SerializerMixin


# =====================================
# Admin Model
# =====================================

class Admin(db.Model, TimestampMixin, OrganizationMixin, ActiveStatusMixin, SerializerMixin):

    __tablename__ = "admins"


    # =================================
    # Columns
    # =====================================

    admin_id = db.Column(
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

    username = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        index=True
    )

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=True,
        index=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    # is_active provided by ActiveStatusMixin

    is_super_admin = db.Column(
        db.Boolean,
        default=False,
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

        backref="admins",

        lazy=True
    )

    user = db.relationship(

        "User",

        back_populates="admin",

        lazy=True
    )

    polls = db.relationship(

        "Poll",

        backref="admin",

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
    def total_polls_created(self):

        return len(self.polls)


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "admin_id": self.admin_id,

            "user_id": self.user_id,

            "organization_id": (
                self.organization_id
            ),

            "username": self.username,

            "email": self.email,

            "is_active": (
                self.is_active
            ),

            "is_super_admin": (
                self.is_super_admin
            ),

            "last_login_at": (
                self.last_login_at
            ),

            "total_polls_created": (
                self.total_polls_created
            ),

            "created_at": (
                self.created_at
            ),

            "updated_at": (
                self.updated_at
            )
        }
