from flask import (
    Blueprint,
    request,
    jsonify
)

from app.decorators.roles import (
    voter_required
)

from app.errors.exceptions import (
    ValidationError
)

from app.services.voter_service import (
    VoterService
)


# =====================================
# Voter Blueprint
# =====================================

voter_bp = Blueprint(

    "voter",

    __name__,

    url_prefix="/voter/api"
)


# =====================================
# Change Password
# =====================================

@voter_bp.route(

    "/change-password",

    methods=["POST"]
)

@voter_required
def change_password():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = VoterService.change_password(
        data
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Force Change Password (First Login)
# =====================================

@voter_bp.route(

    "/force-change-password",

    methods=["POST"]
)

@voter_required
def force_change_password():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = (
        VoterService.force_change_password(
            data
        )
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Get Active Polls
# =====================================

@voter_bp.route(

    "/polls",

    methods=["GET"]
)

@voter_required
def get_active_polls():

    result = (
        VoterService.get_active_polls()
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Get Voter Profile
# =====================================

@voter_bp.route(

    "/profile",

    methods=["GET"]
)

@voter_required

def get_profile():

    result = (
        VoterService.get_profile()
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Request Password Setup Link
# =====================================

@voter_bp.route(

    "/request-password-setup",

    methods=["POST"]
)

@voter_required

def request_password_setup():

    result = (
        VoterService.request_password_setup()
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Get Declared Result Polls
# =====================================

@voter_bp.route(

    "/polls/results",

    methods=["GET"]
)

@voter_required
def get_declared_result_polls():

    result = (
        VoterService.get_declared_result_polls()
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Get Poll Candidates
# =====================================

@voter_bp.route(

    "/polls/<int:poll_id>/candidates",

    methods=["GET"]
)

@voter_required
def get_poll_candidates(poll_id):

    result = (
        VoterService.get_poll_candidates(
            poll_id
        )
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Cast Vote
# =====================================

@voter_bp.route(

    "/polls/<int:poll_id>/vote",

    methods=["POST"]
)

@voter_required
def cast_vote(poll_id):

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = VoterService.cast_vote(

        poll_id,

        data
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# View Result
# =====================================

@voter_bp.route(

    "/polls/<int:poll_id>/results",

    methods=["GET"]
)

@voter_required
def view_result(poll_id):

    result = VoterService.view_result(
        poll_id
    )


    return jsonify({

        "success": True,

        "data": result
    })
