from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Poll Voter Mapping Model
# =====================================

class PollVoter(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "poll_voters"

    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(
            "poll_id",
            "voter_id",
            name="unique_voter_per_poll"
        ),

    )

    # =================================
    # Columns
    # =====================================

    id = db.Column(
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
        nullable=False,
        index=True
    )

    added_by = db.Column(
        db.Integer,
        db.ForeignKey(
            "admins.admin_id"
        ),
        nullable=True
    )

    has_voted = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    voted_at = db.Column(
        db.DateTime,
        nullable=True
    )

    invitation_sent = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    invitation_sent_at = db.Column(
        db.DateTime,
        nullable=True
    )

    access_revoked = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    revoked_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # =================================
    # Relationships
    # =====================================

    poll = db.relationship(
        "Poll",
        back_populates="poll_voters",
        lazy=True
    )

    voter = db.relationship(
        "Voter",
        back_populates="poll_voters",
        lazy=True
    )

    admin = db.relationship(
        "Admin",
        foreign_keys=[added_by],
        lazy=True
    )

    # =================================
    # Helper Properties
    # =====================================

    @property
    def can_vote(self):
        return (
            not self.has_voted
        ) and (
            not self.access_revoked
        )

    # =================================
    # Helper Methods
    # =====================================

    def mark_voted(self):
        self.has_voted = True
        self.voted_at = db.func.now()

    def revoke_access(self):
        self.access_revoked = True
        self.revoked_at = db.func.now()

    def mark_invitation_sent(self):
        self.invitation_sent = True
        self.invitation_sent_at = db.func.now()

    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):
        return {
            "id": self.id,
            "poll_id": self.poll_id,
            "voter_id": self.voter_id,
            "added_by": self.added_by,
            "has_voted": self.has_voted,
            "voted_at": self.voted_at,
            "invitation_sent": self.invitation_sent,
            "invitation_sent_at": self.invitation_sent_at,
            "access_revoked": self.access_revoked,
            "revoked_at": self.revoked_at,
            "can_vote": self.can_vote,
            "added_at": self.created_at  # ✅ Fixed: Use created_at from TimestampMixin
        }