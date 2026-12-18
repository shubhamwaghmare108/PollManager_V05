from flask import (
    Blueprint,
    request,
    jsonify,
    make_response,
    current_app
)

from flask_jwt_extended import (
    set_access_cookies,
    unset_jwt_cookies
)

from app.services.auth_service import (
    AuthService
)

from app.errors.exceptions import (
    ValidationError
)

from app.utils.logger import (
    logger
)


# =====================================
# Auth Blueprint
# =====================================

auth_bp = Blueprint(

    "auth",

    __name__,

    url_prefix="/auth"
)


def _build_auth_cookie_response(result):

    role = result.get("role")
    response = make_response(
        jsonify({
            "success": True,
            "data": result
        })
    )

    set_access_cookies(response, result["token"])

    if role:

        cookie_name = f"{role.lower()}_role"
        response.set_cookie(
            cookie_name,
            role,
            secure=current_app.config.get(
                "JWT_COOKIE_SECURE",
                False
            ),
            samesite=current_app.config.get(
                "JWT_COOKIE_SAMESITE",
                "Lax"
            ),
            httponly=False,
            path="/"
        )

    return response


# =====================================
# Login
# =====================================

@auth_bp.route(

    "/login",

    methods=["POST"]
)

def login():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = AuthService.login(
        data
    )

    logger.info(
        "User login request processed"
    )

    return _build_auth_cookie_response(result)


# =====================================
# Admin Login
# =================================

@auth_bp.route(

    "/admin/login",

    methods=["POST"]
)

def admin_login():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AuthService.admin_login(
        data
    )


    logger.info(
        "Admin logged in"
    )


    return _build_auth_cookie_response(result)

# =====================================
# Request Password Setup Link
# =====================================

@auth_bp.route(

    "/voter/request-password-setup",

    methods=["POST"]
)

def request_password_setup():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AuthService.request_password_setup(
        data
    )


    return jsonify({

        "success": True,

        "data": result
    })


@auth_bp.route(
    "/candidate/request-password-setup",
    methods=["POST"]
)
def request_candidate_password_setup():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = AuthService.request_candidate_password_setup(
        data
    )

    return jsonify({
        "success": True,
        "data": result
    })


@auth_bp.route(
    "/super-admin/request-password-setup",
    methods=["POST"]
)
def request_super_admin_password_setup():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = AuthService.request_super_admin_password_setup(
        data
    )

    return jsonify({
        "success": True,
        "data": result
    })


# =====================================
# Complete Password Setup
# =====================================

@auth_bp.route(

    "/voter/setup-password",

    methods=["POST"]
)

def setup_password():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AuthService.setup_password(
        data
    )


    return jsonify({

        "success": True,

        "data": result
    })


@auth_bp.route(
    "/candidate/setup-password",
    methods=["POST"]
)
def setup_candidate_password():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = AuthService.setup_candidate_password(
        data
    )

    return jsonify({
        "success": True,
        "data": result
    })


@auth_bp.route(
    "/super-admin/setup-password",
    methods=["POST"]
)
def setup_super_admin_password():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    result = AuthService.setup_super_admin_password(
        data
    )

    return jsonify({
        "success": True,
        "data": result
    })

# =====================================
# Voter Login
# =====================================

@auth_bp.route(

    "/voter/login",

    methods=["POST"]
)

def voter_login():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AuthService.voter_login(
        data
    )


    logger.info(
        "Voter logged in"
    )


    return _build_auth_cookie_response(result)


# =====================================
# Candidate Login
# =====================================

@auth_bp.route(

    "/candidate/login",

    methods=["POST"]
)

def candidate_login():

    data = request.get_json(silent=True)


    if not data:

        raise ValidationError(
            "Request body is required"
        )


    result = AuthService.candidate_login(
        data
    )


    logger.info(
        "Candidate logged in"
    )


    return _build_auth_cookie_response(result)


# =====================================
# Logout
# =====================================


@auth_bp.route(

    "/logout",

    methods=["POST"]
)

def logout():

    response = jsonify({

        "success": True,

        "message": "Logged out successfully"
    })

    unset_jwt_cookies(response)

    for role_cookie in (
        "admin_role",
        "super_admin_role",
        "voter_role",
        "candidate_role"
    ):

        response.delete_cookie(
            role_cookie,
            path="/"
        )

    return response
