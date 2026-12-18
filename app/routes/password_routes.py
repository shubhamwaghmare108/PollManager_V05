from flask import (
    Blueprint,
    request,
    jsonify
)

from flask_jwt_extended import (
    jwt_required
)

from app.services.password_service import (
    PasswordService
)

from app.errors.exceptions import (
    ValidationError
)


# =====================================
# Password Blueprint
# =====================================

password_bp = Blueprint(

    "password",

    __name__,

    url_prefix="/password/api"
)


# =====================================
# Request Password Setup Link
# =====================================

@password_bp.route(

    "/setup",

    methods=["POST"]
)

@jwt_required()
def request_password_setup():

    result = (
        PasswordService.request_password_setup()
    )

    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Change Password
# =====================================

@password_bp.route(

    "/change",

    methods=["POST"]
)

@jwt_required()
def change_password():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = (
        PasswordService.change_password(

            current_password=data.get(
                "current_password"
            ),

            new_password=data.get(
                "new_password"
            ),

            confirm_password=data.get(
                "confirm_password"
            )
        )
    )

    return jsonify({

        "success": True,

        "data": result
    })


# =====================================
# Reset Password
# =====================================

@password_bp.route(

    "/reset",

    methods=["POST"]
)

def reset_password():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = (
        PasswordService.reset_password(

            token=data.get("token"),

            new_password=data.get(
                "new_password"
            ),

            confirm_password=data.get(
                "confirm_password"
            )
        )
    )

    return jsonify({

        "success": True,

        "data": result
    })
