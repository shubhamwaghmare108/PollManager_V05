from flask_jwt_extended import (
    get_jwt_identity
)

from sqlalchemy import func

from app.errors.exceptions import (
    NotFoundError,
    ValidationError
)

from app.extensions import db

from app.utils.tenant import (
    get_tenant_object_or_404
)

from app.models.candidate import (
    Candidate
)

from app.models.vote import (
    Vote
)

from app.models.vote_results import (
    VoteResult
)


class CandidateService:

    @staticmethod
    def get_current_candidate():

        candidate_id = int(get_jwt_identity())

        return get_tenant_object_or_404(
            Candidate,
            candidate_id
        )


    @staticmethod
    def get_profile():

        return (
            CandidateService
            .get_current_candidate()
            .to_dict()
        )


    @staticmethod
    def update_profile(data):

        if not data:

            raise ValidationError(
                "Request body is required"
            )

        candidate = (
            CandidateService.get_current_candidate()
        )

        for field in [
            "candidate_name",
            "photo_url",
            "manifesto"
        ]:

            if field in data:

                setattr(
                    candidate,
                    field,
                    data.get(field)
                )

        db.session.commit()

        return candidate.to_dict()


    @staticmethod
    def get_poll():

        candidate = (
            CandidateService.get_current_candidate()
        )

        if not candidate.poll:

            raise NotFoundError(
                "Poll not found"
            )

        return candidate.poll.to_dict()


    @staticmethod
    def get_votes():

        candidate = (
            CandidateService.get_current_candidate()
        )

        votes = Vote.query.filter_by(
            candidate_id=candidate.candidate_id
        ).order_by(
            Vote.voted_at.desc()
        ).all()

        return [
            vote.to_dict()
            for vote in votes
        ]


    @staticmethod
    def get_result():

        candidate = (
            CandidateService.get_current_candidate()
        )

        total_votes = Vote.query.filter_by(
            poll_id=candidate.poll_id
        ).count()

        candidate_votes = Vote.query.filter_by(
            candidate_id=candidate.candidate_id
        ).count()

        vote_percentage = 0

        if total_votes:

            vote_percentage = round(
                (candidate_votes / total_votes) * 100,
                2
            )

        rank_rows = (
            db.session.query(
                Vote.candidate_id,
                func.count(Vote.vote_id).label("vote_count")
            )
            .filter(Vote.poll_id == candidate.poll_id)
            .group_by(Vote.candidate_id)
            .order_by(func.count(Vote.vote_id).desc())
            .all()
        )

        rank = None

        for index, row in enumerate(
            rank_rows,
            start=1
        ):

            if row.candidate_id == candidate.candidate_id:

                rank = index

                break

        stored_result = VoteResult.query.filter_by(
            poll_id=candidate.poll_id,
            candidate_id=candidate.candidate_id
        ).first()

        return {

            "candidate_id": candidate.candidate_id,

            "poll_id": candidate.poll_id,

            "total_votes": candidate_votes,

            "vote_percentage": vote_percentage,

            "rank": (
                stored_result.rank
                if stored_result and stored_result.rank
                else rank
            ),

            "is_winner": (
                stored_result.is_winner
                if stored_result
                else False
            ),

            "published_at": (
                stored_result.published_at
                if stored_result
                else None
            )
        }
