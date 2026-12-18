from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Candidate Model
# =====================================

class Candidate(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "candidates"

    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "poll_id",

            "voter_id",

            name="unique_candidate_per_poll"
        ),

    )

    # =================================
    # Columns
    # =====================================

    candidate_id = db.Column(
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

    voter_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "voters.voter_id"
        ),
        nullable=True,
        index=True
    )

    party_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "parties.party_id"
        ),
        nullable=False,
        index=True
    )

    candidate_name = db.Column(
        db.String(150),
        nullable=True,
        index=True
    )

    photo_url = db.Column(
        db.String(500),
        nullable=True
    )

    manifesto = db.Column(
        db.Text,
        nullable=True
    )

    is_approved = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    approved_by = db.Column(
        db.Integer,
        db.ForeignKey(
            "admins.admin_id"
        ),
        nullable=True
    )

    approved_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # created_at, updated_at provided by TimestampMixin

    # =================================
    # Relationships
    # =====================================

    poll = db.relationship(
        "Poll",
        back_populates="candidates",
        lazy=True
    )

    party = db.relationship(
        "Party",
        back_populates="candidates",
        lazy=True
    )

    voter = db.relationship(
        "Voter",
        back_populates="candidate_profile",
        uselist=False,
        lazy=True
    )

    approver = db.relationship(
        "Admin",
        foreign_keys=[approved_by],
        lazy=True
    )

    votes = db.relationship(
        "Vote",
        back_populates="candidate",
        lazy=True,
        cascade="all, delete-orphan"
    )

    results = db.relationship(
        "VoteResult",
        backref="candidate",
        lazy=True,
        cascade="all, delete-orphan"
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def total_votes(self):
        return len(self.votes)

    @property
    def approval_status(self):
        return (
            "APPROVED"
            if self.is_approved
            else "PENDING"
        )

    # =================================
    # Helper Methods
    # =====================================

    def approve(
        self,
        admin_id
    ):
        self.is_approved = True
        self.approved_by = admin_id
        self.approved_at = db.func.now()

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "candidate_id": self.candidate_id,
            "poll_id": self.poll_id,
            "voter_id": self.voter_id,
            "party_id": self.party_id,
            "candidate_name": (
                self.candidate_name
                or (
                    self.voter.name
                    if self.voter else None
                )
            ),
            "candidate_email": (
                self.voter.email
                if self.voter else None
            ),
            "party_name": (
                self.party.party_name
                if self.party else None
            ),
            "photo_url": self.photo_url,
            "manifesto": self.manifesto,
            "is_approved": self.is_approved,
            "approval_status": self.approval_status,
            "approved_by": self.approved_by,
            "approved_at": self.approved_at,
            "total_votes": self.total_votes,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }