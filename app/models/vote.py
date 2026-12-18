from app.extensions import db
from app.models.mixins import SerializerMixin, TimestampMixin


# =====================================
# Vote Model
# =====================================

class Vote(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "votes"


    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "poll_id",

            "voter_id",

            name="unique_vote_per_poll"
        ),

    )


    # =================================
    # Columns
    # =====================================

    vote_id = db.Column(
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

    candidate_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "candidates.candidate_id"
        ),
        nullable=False,
        index=True
    )

    ip_address = db.Column(
        db.String(100),
        nullable=True
    )

    user_agent = db.Column(
        db.Text,
        nullable=True
    )

    device_info = db.Column(
        db.Text,
        nullable=True
    )

    vote_hash = db.Column(
        db.String(255),
        nullable=True,
        unique=True,
        index=True
    )

    is_valid = db.Column(
        db.Boolean,
        default=True,
        nullable=False,
        index=True
    )

    voted_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        index=True
    )

    # =================================
    # Relationships
    # =================================
    candidate = db.relationship("Candidate", back_populates="votes", lazy=True)
    voter = db.relationship("Voter", back_populates="votes", lazy=True)
    poll = db.relationship("Poll", back_populates="votes", lazy=True)
    # =====================================

    def to_dict(self):

        return {

            "vote_id": (
                self.vote_id
            ),

            "poll_id": (
                self.poll_id
            ),

            "voter_id": (
                self.voter_id
            ),

            "candidate_id": (
                self.candidate_id
            ),

            "vote_hash": (
                self.vote_hash
            ),

            "is_valid": (
                self.is_valid
            ),

            "ip_address": (
                self.ip_address
            ),

            "device_info": (
                self.device_info
            ),

            "voted_at": (
                self.voted_at
            )
        }
