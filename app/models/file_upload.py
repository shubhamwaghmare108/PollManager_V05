from app.extensions import db
from app.models.mixins import TimestampMixin, SoftDeleteMixin, SerializerMixin


# =====================================
# File Upload Model
# =====================================

class FileUpload(db.Model, TimestampMixin, SoftDeleteMixin, SerializerMixin):

    __tablename__ = "file_uploads"

    # =================================
    # Columns
    # =====================================

    file_upload_id = db.Column(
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

    uploaded_by = db.Column(
        db.Integer,
        nullable=False,
        index=True
    )

    file_name = db.Column(
        db.String(255),
        nullable=False
    )

    original_file_name = db.Column(
        db.String(255),
        nullable=True
    )

    file_path = db.Column(
        db.String(500),
        nullable=False,
        unique=True
    )

    file_url = db.Column(
        db.String(500),
        nullable=True
    )

    mime_type = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    file_extension = db.Column(
        db.String(20),
        nullable=True
    )

    file_size = db.Column(
        db.BigInteger,
        nullable=True
    )

    checksum = db.Column(
        db.String(255),
        nullable=True,
        unique=True,
        index=True
    )

    category = db.Column(
        db.String(50),
        nullable=False,
        default="GENERAL",
        index=True
    )

    visibility = db.Column(
        db.String(20),
        nullable=False,
        default="PRIVATE",
        index=True
    )

    # created_at provided by TimestampMixin (removed duplicate)

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(
        "Organization",
        backref="files",
        lazy=True
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def is_image(self):
        return (
            self.mime_type.startswith(
                "image/"
            )
        )

    @property
    def is_pdf(self):
        return (
            self.mime_type ==
            "application/pdf"
        )

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "file_upload_id": self.file_upload_id,
            "organization_id": self.organization_id,
            "uploaded_by": self.uploaded_by,
            "file_name": self.file_name,
            "original_file_name": self.original_file_name,
            "file_path": self.file_path,
            "file_url": self.file_url,
            "mime_type": self.mime_type,
            "file_extension": self.file_extension,
            "file_size": self.file_size,
            "checksum": self.checksum,
            "category": self.category,
            "visibility": self.visibility,
            "is_deleted": self.is_deleted,
            "deleted_at": self.deleted_at,
            "is_image": self.is_image,
            "is_pdf": self.is_pdf,
            "created_at": self.created_at  # From TimestampMixin
        }