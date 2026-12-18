from flask import (
    Blueprint,
    request,
    jsonify
)

from app.decorators.roles import (
    admin_required
)

from app.utils.tenant import (
    get_tenant_object_or_404,
    organization_query,
    organization_required
)

from app.models.poll import (
    Poll
)

from app.models.party import (
    Party
)

from app.models.candidate import (
    Candidate
)

from app.models.poll_voter import (
    PollVoter
)

from app.errors.exceptions import (
    ValidationError
)

from app.services.admin_service import (
    AdminService
)

from app.extensions import (
    db
)


# =====================================
# Admin Blueprint
# =====================================

admin_bp = Blueprint(

    "admin",

    __name__,

    url_prefix="/admin/api"
)

# =====================================
# Setup Admin Password  
# =====================================
@admin_bp.route("/setup-password", methods=["POST"])

def setup_password():
    data = request.get_json(silent=True)
    if not data:
        raise ValidationError("Request body is required")
    
    result = AdminService.setup_password(
        token=data.get("token"),
        password=data.get("password")
    )
    
    return jsonify({"success": True, "data": result})

# =====================================
# Get All Polls
# =====================================

@admin_bp.route(

    "/polls",

    methods=["GET"]
)

@admin_required
@organization_required()
def get_polls():

    polls = organization_query(Poll).order_by(
        Poll.poll_id.desc()
    ).all()


    return jsonify({

        "success": True,

        "data": [

            poll.to_dict()

            for poll in polls
        ]
    })


# =====================================
# Get Single Poll Details
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>",

    methods=["GET"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def get_poll_details(poll_id):

    poll = get_tenant_object_or_404(
        Poll,
        poll_id
    )


    parties = Party.query.filter_by(
        poll_id=poll_id
    ).all()


    candidates = Candidate.query.filter_by(
        poll_id=poll_id
    ).all()


    poll_voters = (
        PollVoter.query.filter_by(
            poll_id=poll_id
        ).all()
    )


    voter_data = []


    for poll_voter in poll_voters:

        voter = poll_voter.voter


        voter_data.append({

            "voter_id": voter.voter_id,

            "name": voter.name,

            "email": voter.email,

            "has_voted": (
                poll_voter.has_voted
            )
        })


    return jsonify({

        "success": True,

        "data": {

            **poll.to_dict(),

            "parties": [

                party.to_dict()

                for party in parties
            ],

            "candidates": [

                candidate.to_dict()

                for candidate in candidates
            ],

            "voters": voter_data
        }
    })


# =====================================
# Create Poll
# =====================================

@admin_bp.route(

    "/polls",

    methods=["POST"]
)

@admin_required
@organization_required()
def create_poll():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AdminService.create_poll(
        data
    )


    return jsonify({

        "success": True,

        "message": (
            "Poll created successfully"
        ),

        "data": result
    })


# =====================================
# Add Party
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/parties",

    methods=["POST"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def add_party(poll_id):

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AdminService.add_party(

        poll_id,

        data
    )


    return jsonify({

        "success": True,

        "message": (
            "Party added successfully"
        ),

        "data": result
    })


# =====================================
# Add Candidate
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/candidates",

    methods=["POST"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def add_candidate(poll_id):

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AdminService.add_candidate(

        poll_id,

        data
    )


    return jsonify({

        "success": True,

        "message": (
            "Candidate added successfully"
        ),

        "data": result
    })


# =====================================
# Upload Voters CSV
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/upload-voters",

    methods=["POST"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def upload_voters(poll_id):

    file = request.files.get("file")


    result = (
        AdminService.upload_voters_csv(

            poll_id,

            file
        )
    )


    return jsonify({

        "success": True,

        "message": (
            "Voters uploaded successfully"
        ),

        "data": result
    })


# =====================================
# Start Poll
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/start",

    methods=["POST"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def start_poll(poll_id):

    result = AdminService.start_poll(
        poll_id
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Stop Poll
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/stop",

    methods=["POST"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def stop_poll(poll_id):

    result = AdminService.stop_poll(
        poll_id
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Check Poll Status
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/status",

    methods=["GET"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def check_poll_status(poll_id):

    poll = get_tenant_object_or_404(
        Poll,
        poll_id
    )

    return jsonify({

        "success": True,

        "data": {

            "poll_id": poll.poll_id,

            "title": poll.title,

            "status": poll.status,

            "result_declared": (
                poll.result_declared
            )
        }
    })


# =====================================
# Declare Result
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/declare-result",

    methods=["POST"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def declare_result(poll_id):

    result = (
        AdminService.declare_result(
            poll_id
        )
    )


    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# View Poll Result
# =====================================

@admin_bp.route(

    "/polls/<int:poll_id>/results",

    methods=["GET"]
)

@admin_required
@organization_required(model=Poll, id_arg="poll_id")
def get_poll_result(poll_id):

    result = (
        AdminService.get_poll_result(
            poll_id
        )
    )


    return jsonify({

        "success": True,

        "data": result
    })

