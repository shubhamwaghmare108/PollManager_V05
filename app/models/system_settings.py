from app.extensions import db
from app.models.mixins import SerializerMixin,TimestampMixin


# =====================================
# System Settings Model
# =====================================

class SystemSetting(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "system_settings"

    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "organization_id",

            "setting_key",

            name="unique_org_setting"
        ),

    )

    # =================================
    # Columns
    # =====================================

    system_setting_id = db.Column(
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

    setting_key = db.Column(
        db.String(150),
        nullable=False,
        index=True
    )

    setting_value = db.Column(
        db.Text,
        nullable=True
    )

    data_type = db.Column(
        db.String(50),
        default="STRING",
        nullable=False
    )

    category = db.Column(
        db.String(100),
        default="GENERAL",
        nullable=False,
        index=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    is_public = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    is_editable = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    updated_by = db.Column(
        db.Integer,
        nullable=True
    )

    # =================================
    # Relationships
    # =====================================

    organization = db.relationship(

        "Organization",

        backref="settings",

        lazy=True
    )

    # =================================
    # Helper Methods
    # =====================================

    def set_value(

        self,

        value
    ):

        self.setting_value = str(value)


    def get_boolean(self):

        return (

            self.setting_value.lower()

            in ["true", "1", "yes"]

            if self.setting_value

            else False
        )


    def get_integer(self):

        return (

            int(self.setting_value)

            if self.setting_value

            else 0
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "system_setting_id": (
                self.system_setting_id
            ),

            "organization_id": (
                self.organization_id
            ),

            "setting_key": (
                self.setting_key
            ),

            "setting_value": (
                self.setting_value
            ),

            "data_type": (
                self.data_type
            ),

            "category": (
                self.category
            ),

            "description": (
                self.description
            ),

            "is_public": (
                self.is_public
            ),

            "is_editable": (
                self.is_editable
            ),

            "updated_by": (
                self.updated_by
            ),

            "created_at": (
                self.created_at
            ),

            "updated_at": (
                self.updated_at
            )
        }
