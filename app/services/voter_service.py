from flask_jwt_extended import (
    get_jwt_identity
)

from app.extensions import db

from app.models.poll import (
    Poll
)

from app.models.voter import (
    Voter
)

from app.models.candidate import (
    Candidate
)

from app.models.poll_voter import (
    PollVoter
)

from app.models.vote import (
    Vote
)

from app.errors.exceptions import (
    ValidationError,
    NotFoundError,
    AuthenticationError
)

from app.validators.validators import (
    validate_required,
    validate_password
)

from app.services.mail_service import (
    MailService
)

from app.utils.logger import (
    logger
)

from app.utils.tenant import (
    get_tenant_object_or_404,
    organization_query
)


# =====================================
# Voter Service
# =====================================

class VoterService:

    @staticmethod
    def _get_current_voter():

        voter_id = get_jwt_identity()

        return get_tenant_object_or_404(
            Voter,
            voter_id
        )


    # =================================
    # Change Password
    # =================================

    @staticmethod
    def change_password(data):

        voter_id = get_jwt_identity()

        current_password = data.get(
            "current_password"
        )

        new_password = data.get(
            "new_password"
        )

        confirm_password = data.get(
            "confirm_password"
        )


        validate_required(
            current_password,
            "Current password"
        )

        validate_required(
            new_password,
            "New password"
        )

        validate_required(
            confirm_password,
            "Confirm password"
        )

        validate_password(
            new_password
        )


        if new_password != confirm_password:

            raise ValidationError(
                "New passwords do not match"
            )


        voter = VoterService._get_current_voter()


        if not voter.check_password(
            current_password
        ):

            raise AuthenticationError(
                "Current password is incorrect"
            )


        if voter.check_password(
            new_password
        ):

            raise ValidationError(
                "New password must be different"
            )


        voter.set_password(
            new_password
        )

        voter.password_change_required = False

        db.session.commit()


        logger.info(
            f"Voter {voter_id} changed password"
        )


        return {

            "message": (
                "Password changed successfully"
            )
        }


    # =================================
    # Force Change Password (First Login)
    # =================================

    @staticmethod
    def force_change_password(data):
        """
        Used for first-time password change when voter logs in
        with a temporary password. Does not require current password.
        """

        voter_id = get_jwt_identity()

        new_password = data.get(
            "new_password"
        )

        confirm_password = data.get(
            "confirm_password"
        )


        validate_required(
            new_password,
            "New password"
        )

        validate_required(
            confirm_password,
            "Confirm password"
        )

        validate_password(
            new_password
        )


        if new_password != confirm_password:

            raise ValidationError(
                "New passwords do not match"
            )


        voter = VoterService._get_current_voter()


        if not voter.password_change_required:

            raise ValidationError(
                "Password change not required"
            )


        if voter.check_password(
            new_password
        ):

            raise ValidationError(
                "New password must be different "
                "from temporary password"
            )


        voter.set_password(
            new_password
        )

        voter.password_change_required = False

        db.session.commit()


        logger.info(
            f"Voter {voter_id} completed "
            f"initial password setup"
        )


        return {

            "message": (
                "Password changed successfully. "
                "You can now access your dashboard."
            )
        }


    # =================================
    # Get Active Polls
    # =================================

    @staticmethod
    def get_active_polls():

        voter_id = get_jwt_identity()

        poll_voters = PollVoter.query.filter_by(
            voter_id=voter_id
        ).all()

        poll_ids = [pv.poll_id for pv in poll_voters]

        polls = (
            organization_query(Poll)
            .filter(
                Poll.poll_id.in_(poll_ids),
                Poll.status == "ACTIVE"
            )
            .all()
        )

        return [poll.to_dict() for poll in polls]


    # =================================
    # Get Declared Result Polls
    # =================================

    @staticmethod
    def get_declared_result_polls():

        voter_id = get_jwt_identity()

        poll_voters = PollVoter.query.filter_by(
            voter_id=voter_id
        ).all()

        poll_ids = [pv.poll_id for pv in poll_voters]

        polls = (
            organization_query(Poll)
            .filter(
                Poll.poll_id.in_(poll_ids),
                Poll.status == "CLOSED",
                Poll.result_declared == True
            )
            .all()
        )

        return [poll.to_dict() for poll in polls]


    # =================================
    # Get Voter Profile
    # =================================

    @staticmethod
    def get_profile():

        voter_id = get_jwt_identity()


        voter = VoterService._get_current_voter()


        voter_data = voter.to_dict()
        voter_data["password_change_required"] = (
            voter.password_change_required
        )

        return voter_data


    # =================================
    # Request Password Setup Link
    # =================================

    @staticmethod
    def request_password_setup():

        voter_id = get_jwt_identity()


        voter = VoterService._get_current_voter()


        token = (
            MailService.create_password_setup_token(
                voter
            )
        )


        mail_sent = (
            MailService.send_voter_password_setup_mail(
                voter,
                token
            )
        )


        if not mail_sent:

            raise ValidationError(
                "Failed to send password setup email"
            )


        return {
            "message": (
                "Password setup link sent to your email"
            )
        }


    # =================================
    # Get Poll Candidates
    # =================================

    @staticmethod
    def get_poll_candidates(poll_id):

        voter_id = get_jwt_identity()

        poll = get_tenant_object_or_404(
            Poll,
            poll_id
        )

        poll_voter = PollVoter.query.filter_by(
            poll_id=poll_id,
            voter_id=voter_id
        ).first()


        if not poll_voter:

            raise ValidationError(
                "You are not eligible "
                "for this poll"
            )


        candidates = Candidate.query.filter_by(
            poll_id=poll_id
        ).all()


        return [

            candidate.to_dict()

            for candidate in candidates
        ]


    # =================================
    # Cast Vote
    # =================================

    @staticmethod
    def cast_vote(

        poll_id,

        data
    ):

        voter_id = get_jwt_identity()

        candidate_id = data.get(
            "candidate_id"
        )


        # =============================
        # Validate Poll
        # =============================

        poll = get_tenant_object_or_404(
            Poll,
            poll_id
        )


        if poll.status != "ACTIVE":

            raise ValidationError(
                "Poll is not active"
            )


        # =============================
        # Validate Poll Voter
        # =============================

        poll_voter = PollVoter.query.filter_by(

            poll_id=poll_id,

            voter_id=voter_id

        ).first()


        if not poll_voter:

            raise ValidationError(
                "You are not eligible "
                "for this poll"
            )


        if poll_voter.has_voted:

            raise ValidationError(
                "You have already voted"
            )


        # =============================
        # Validate Candidate
        # =============================

        candidate = Candidate.query.filter_by(

            candidate_id=candidate_id,

            poll_id=poll_id

        ).first()


        if not candidate:

            raise ValidationError(
                "Invalid candidate"
            )


        # =============================
        # Create Vote
        # =============================

        vote = Vote(

            poll_id=poll_id,

            voter_id=voter_id,

            candidate_id=candidate_id
        )


        db.session.add(vote)


        # =============================
        # Update Poll Voter
        # =============================

        poll_voter.has_voted = True


        db.session.commit()


        logger.info(
            f"Voter {voter_id} "
            f"voted in poll {poll_id}"
        )


        return {

            "message": (
                "Vote cast successfully"
            )
        }


    # =================================
    # View Result
    # =================================

    @staticmethod
    def view_result(poll_id):

        voter_id = get_jwt_identity()

        poll = get_tenant_object_or_404(
            Poll,
            poll_id
        )


        poll_voter = PollVoter.query.filter_by(

            poll_id=poll_id,

            voter_id=voter_id

        ).first()


        if not poll_voter:

            raise ValidationError(
                "You are not eligible "
                "for this poll"
            )


        if not poll.result_declared:

            raise ValidationError(
                "Result not declared yet"
            )


        candidates = Candidate.query.filter_by(
            poll_id=poll_id
        ).all()


        total_eligible = PollVoter.query.filter_by(
            poll_id=poll_id
        ).count()


        total_votes = Vote.query.filter_by(
            poll_id=poll_id
        ).count()


        candidate_results = []


        for candidate in candidates:

            vote_count = Vote.query.filter_by(

                poll_id=poll_id,

                candidate_id=(
                    candidate.candidate_id
                )

            ).count()


            vote_percentage = 0


            if total_votes:

                vote_percentage = round(
                    (vote_count / total_votes) * 100,
                    2
                )


            candidate_results.append({

                "candidate_id": candidate.candidate_id,

                "candidate_name": (
                    candidate.candidate_name
                ),

                "party_name": (
                    candidate.party.party_name
                    if candidate.party
                    else None
                ),

                "manifesto": candidate.manifesto,

                "votes": vote_count,

                "vote_percentage": vote_percentage
            })


        candidate_results.sort(
            key=lambda item: item["votes"],
            reverse=True
        )


        for index, item in enumerate(
            candidate_results,
            start=1
        ):

            item["rank"] = index


        winner = (
            candidate_results[0]
            if candidate_results and total_votes > 0
            else None
        )


        is_tie = False


        if winner and len(candidate_results) > 1:

            is_tie = (
                candidate_results[1]["votes"]
                == winner["votes"]
            )


        turnout_percentage = 0


        if total_eligible:

            turnout_percentage = round(
                (total_votes / total_eligible) * 100,
                2
            )


        return {

            "poll": poll.to_dict(),

            "summary": {

                "total_candidates": len(
                    candidate_results
                ),

                "total_eligible_voters": (
                    total_eligible
                ),

                "total_votes": total_votes,

                "turnout_percentage": (
                    turnout_percentage
                ),

                "is_tie": is_tie
            },

            "winner": winner,

            "candidates": candidate_results
        }
