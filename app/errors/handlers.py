from flask import (
    jsonify
)

from werkzeug.exceptions import (
    HTTPException
)

from sqlalchemy.exc import (
    IntegrityError,
    SQLAlchemyError
)

from app.errors.exceptions import (
    AppError
)

from app.extensions import (
    db,
    jwt
)

from app.models.refresh_token import (
    RefreshToken
)

from app.models.user_session import (
    UserSession
)

from app.utils.logger import (
    logger
)


def error_response(

    message,

    status_code,

    error_code=None,

    details=None
):

    payload = {

        "success": False,

        "message": message
    }

    if error_code:

        payload["error_code"] = error_code

    if details is not None:

        payload["details"] = details

    return jsonify(payload), status_code


def _rollback_session():

    try:

        db.session.rollback()

    except Exception:

        logger.exception(
            "Failed to rollback database session"
        )

        raise


def _safe_rollback_session():

    try:

        _rollback_session()

    except Exception:

        logger.exception(
            "Rollback failed while handling an exception"
        )


def _snake_case_error_name(name):

    if not name:

        return "http_exception"

    return name.lower().replace(" ", "_")


def register_error_handlers(app):

    @app.errorhandler(AppError)
    def handle_app_error(error):

        _safe_rollback_session()

        logger.warning(
            "%s: %s",
            error.error_code,
            error.message
        )

        return jsonify(
            error.to_dict()
        ), error.status_code


    @jwt.unauthorized_loader
    def handle_missing_token(error):

        return error_response(
            "Authorization token is required",
            401
        )


    @jwt.invalid_token_loader
    def handle_invalid_token(error):

        return error_response(
            "Invalid authorization token",
            422
        )


    @jwt.expired_token_loader
    def handle_expired_token(
        jwt_header,
        jwt_payload
    ):

        return error_response(
            "Authorization token has expired",
            401
        )


    @jwt.revoked_token_loader
    def handle_revoked_token(
        jwt_header,
        jwt_payload
    ):

        return error_response(
            "Authorization token has been revoked",
            401
        )


    @jwt.needs_fresh_token_loader
    def handle_stale_token(
        jwt_header,
        jwt_payload
    ):

        return error_response(
            "Fresh authorization token is required",
            401
        )


    @jwt.token_in_blocklist_loader
    def check_token_revocation(jwt_header, jwt_payload):

        token_type = jwt_payload.get("type", "").lower()
        jti = jwt_payload.get("jti")

        if not jti:
            return True

        if token_type == "access":
            session = (
                UserSession.query
                .filter_by(jwt_jti=jti)
                .first()
            )

            return (
                session is not None
                and not session.is_valid
            )

        if token_type == "refresh":
            refresh_token = (
                RefreshToken.query
                .filter_by(jti=jti)
                .first()
            )

            return (
                refresh_token is None
                or not refresh_token.is_active
            )

        return True


    @app.errorhandler(HTTPException)
    def handle_http_error(error):

        return error_response(
            error.description or error.name,
            error.code or 500,
            _snake_case_error_name(error.name)
        )


    @app.errorhandler(IntegrityError)
    def handle_integrity_error(error):

        _safe_rollback_session()

        logger.warning(
            "Database integrity error: %s",
            error.orig
        )

        return error_response(
            "Resource already exists or violates a database constraint",
            409,
            "database_integrity_error"
        )


    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):

        _safe_rollback_session()

        logger.exception(
            "Database error"
        )

        return error_response(
            "Database error",
            500,
            "database_error"
        )


    @app.errorhandler(Exception)
    def handle_unexpected_error(error):

        _safe_rollback_session()

        logger.exception(
            "Unhandled exception"
        )

        return error_response(
            "Internal server error",
            500,
            "internal_server_error"
        )
