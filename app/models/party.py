
from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Party Model
# =====================================

class Party(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "parties"

    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "poll_id",

            "party_name",

            name="unique_party_per_poll"
        ),

    )


    # =================================
    # Columns
    # =====================================

    party_id = db.Column(
        db.Integer,
        primary_key=True
    )

    poll_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "polls.poll_id"
        ),
        nullable=False,
        index=True
    )

    party_name = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    short_name = db.Column(
        db.String(20),
        nullable=True
    )

    logo_url = db.Column(
        db.String(500),
        nullable=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    founded_year = db.Column(
        db.Integer,
        nullable=True
    )

    website = db.Column(
        db.String(255),
        nullable=True
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )

    # created_at, updated_at provided by TimestampMixin


    # =================================
    # Relationships
    # =====================================

    candidates = db.relationship(

        "Candidate",

        back_populates="party",

        lazy=True,

        cascade="all, delete-orphan"
    )


    # =================================
    # Helper Properties
    # =====================================

    @property
    def total_candidates(self):

        return len(self.candidates)


    @property
    def total_votes(self):

        return sum(

            candidate.total_votes

            for candidate in self.candidates
        )


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "party_id": (
                self.party_id
            ),

            "poll_id": (
                self.poll_id
            ),

            "party_name": (
                self.party_name
            ),

            "short_name": (
                self.short_name
            ),

            "logo_url": (
                self.logo_url
            ),

            "description": (
                self.description
            ),

            "founded_year": (
                self.founded_year
            ),

            "website": (
                self.website
            ),

            "is_active": (
                self.is_active
            ),

            "total_candidates": (
                self.total_candidates
            ),

            "total_votes": (
                self.total_votes
            ),

            "created_at": (
                self.created_at
            ),

            "updated_at": (
                self.updated_at
            )
        }
