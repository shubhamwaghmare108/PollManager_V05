from flask import (
    Blueprint,
    jsonify,
    request
)

from app.decorators.roles import (
    candidate_required
)

from app.services.candidate_service import (
    CandidateService
)


candidate_bp = Blueprint(

    "candidate",

    __name__,

    url_prefix="/candidate/api"
)


@candidate_bp.route(

    "/profile",

    methods=["GET"]
)
@candidate_required
def get_profile():

    return jsonify({

        "success": True,

        "data": CandidateService.get_profile()
    })


@candidate_bp.route(

    "/profile",

    methods=["PATCH"]
)
@candidate_required
def update_profile():

    result = CandidateService.update_profile(
        request.get_json(silent=True)
    )

    return jsonify({

        "success": True,

        "message": "Candidate profile updated successfully",

        "data": result
    })


@candidate_bp.route(

    "/poll",

    methods=["GET"]
)
@candidate_required
def get_poll():

    return jsonify({

        "success": True,

        "data": CandidateService.get_poll()
    })


@candidate_bp.route(

    "/votes",

    methods=["GET"]
)
@candidate_required
def get_votes():

    return jsonify({

        "success": True,

        "data": CandidateService.get_votes()
    })


@candidate_bp.route(

    "/result",

    methods=["GET"]
)
@candidate_required
def get_result():

    return jsonify({

        "success": True,

        "data": CandidateService.get_result()
    })
