from app.extensions import db


# =====================================
# Timestamp Mixin
# =====================================

class TimestampMixin:


    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        nullable=False,
        index=True
    )

    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now(),
        nullable=True
    )


# =====================================
# Soft Delete Mixin
# =====================================

class SoftDeleteMixin:


    is_deleted = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    deleted_at = db.Column(
        db.DateTime,
        nullable=True
    )


    def soft_delete(self):

        self.is_deleted = True

        self.deleted_at = db.func.now()


    def restore(self):

        self.is_deleted = False

        self.deleted_at = None


# =====================================
# Organization Mixin
# =====================================

class OrganizationMixin:


    organization_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "organizations.organization_id"
        ),
        nullable=True,
        index=True
    )


# =====================================
# Active Status Mixin
# =====================================

class ActiveStatusMixin:


    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )


# =====================================
# Serializer Mixin
# =====================================

class SerializerMixin:


    def serialize_common_fields(self):

        data = {}

        if hasattr(self, "created_at"):

            data["created_at"] = (
                self.created_at
            )

        if hasattr(self, "updated_at"):

            data["updated_at"] = (
                self.updated_at
            )

        if hasattr(self, "is_deleted"):

            data["is_deleted"] = (
                self.is_deleted
            )

        return data
