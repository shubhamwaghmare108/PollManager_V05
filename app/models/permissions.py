from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Permission Model
# =====================================

class Permission(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "permissions"


    # =================================
    # Columns
    # =====================================

    permission_id = db.Column(
        db.Integer,
        primary_key=True
    )

    permission_name = db.Column(
        db.String(150),
        nullable=False,
        unique=True,
        index=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    module = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "permission_id": (
                self.permission_id
            ),

            "permission_name": (
                self.permission_name
            ),

            "description": (
                self.description
            ),

            "module": (
                self.module
            ),

            "created_at": (
                self.created_at
            )
        }


# =====================================
# Role Permission Model
# =====================================

class RolePermission(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "role_permissions"


    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "role_name",

            "permission_id",

            "organization_id",

            name="unique_role_permission"
        ),

    )


    # =================================
    # Columns
    # =====================================

    role_permission_id = db.Column(
        db.Integer,
        primary_key=True
    )

    role_name = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )

    permission_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "permissions.permission_id"
        ),
        nullable=False,
        index=True
    )

    organization_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "organizations.organization_id"
        ),
        nullable=True,
        index=True
    )


    # =================================
    # Relationships
    # =====================================

    permission = db.relationship(

        "Permission",

        backref="role_permissions",

        lazy=True
    )

    organization = db.relationship(

        "Organization",

        lazy=True
    )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "role_permission_id": (
                self.role_permission_id
            ),

            "role_name": (
                self.role_name
            ),

            "permission_id": (
                self.permission_id
            ),

            "permission_name": (

                self.permission.permission_name

                if self.permission else None
            ),

            "organization_id": (
                self.organization_id
            ),

            "created_at": (
                self.created_at
            )
        }


class UserPermission(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "user_permissions"

    __table_args__ = (

        db.UniqueConstraint(

            "user_id",

            "permission_id",

            "organization_id",

            name="unique_user_permission"
        ),

    )

    user_permission_id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.user_id"
        ),
        nullable=False,
        index=True
    )

    permission_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "permissions.permission_id"
        ),
        nullable=False,
        index=True
    )

    organization_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "organizations.organization_id"
        ),
        nullable=True,
        index=True
    )

    is_allowed = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )

    permission = db.relationship(
        "Permission",
        backref="user_permissions",
        lazy=True
    )

    def to_dict(self):

        return {
            "user_permission_id": self.user_permission_id,
            "user_id": self.user_id,
            "permission_id": self.permission_id,
            "permission_name": (
                self.permission.permission_name
                if self.permission else None
            ),
            "organization_id": self.organization_id,
            "is_allowed": self.is_allowed,
            "created_at": self.created_at
        }