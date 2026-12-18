from app.extensions import db
from app.models.mixins import TimestampMixin, SerializerMixin


# =====================================
# Vote Result Model
# =====================================

class VoteResult(db.Model, TimestampMixin, SerializerMixin):

    __tablename__ = "vote_results"

    # =================================
    # Unique Constraints
    # =====================================

    __table_args__ = (

        db.UniqueConstraint(

            "poll_id",

            "candidate_id",

            name="unique_result_per_candidate"
        ),

    )


    # =================================
    # Columns
    # =====================================

    result_id = db.Column(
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

    candidate_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "candidates.candidate_id"
        ),
        nullable=False,
        index=True
    )

    total_votes = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )

    vote_percentage = db.Column(
        db.Float,
        default=0.0,
        nullable=False
    )

    rank = db.Column(
        db.Integer,
        nullable=True
    )

    is_winner = db.Column(
        db.Boolean,
        default=False,
        nullable=False,
        index=True
    )

    calculated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        index=True
    )

    published_at = db.Column(
        db.DateTime,
        nullable=True
    )


    # =================================
    # Helper Methods
    # =====================================

    def publish(self):

        self.published_at = db.func.now()


    # =================================
    # Convert To Dictionary
    # =====================================

    def to_dict(self):

        return {

            "result_id": (
                self.result_id
            ),

            "poll_id": (
                self.poll_id
            ),

            "candidate_id": (
                self.candidate_id
            ),

            "candidate_name": (

                self.candidate.voter.name

                if (
                    self.candidate and
                    self.candidate.voter
                )

                else None
            ),

            "party_name": (

                self.candidate.party.party_name

                if (
                    self.candidate and
                    self.candidate.party
                )

                else None
            ),

            "total_votes": (
                self.total_votes
            ),

            "vote_percentage": (
                self.vote_percentage
            ),

            "rank": (
                self.rank
            ),

            "is_winner": (
                self.is_winner
            ),

            "calculated_at": (
                self.calculated_at
            ),

            "published_at": (
                self.published_at
            )
        }
