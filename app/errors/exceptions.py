class AppError(Exception):

    status_code = 400

    error_code = "application_error"


    def __init__(

        self,

        message="Application error",

        status_code=None,

        details=None,

        error_code=None
    ):

        self.message = message

        self.status_code = (
            status_code
            or self.status_code
        )

        self.details = details

        self.error_code = (
            error_code
            or self.error_code
        )

        super().__init__(
            self.message
        )


    def to_dict(self):

        data = {

            "success": False,

            "message": self.message
        }

        if self.error_code:

            data["error_code"] = self.error_code

        if self.details is not None:

            data["details"] = self.details

        return data


class ValidationError(AppError):

    status_code = 400

    error_code = "validation_error"


class AuthenticationError(AppError):

    status_code = 401

    error_code = "authentication_error"


class AuthorizationError(AppError):

    status_code = 403

    error_code = "authorization_error"


class NotFoundError(AppError):

    status_code = 404

    error_code = "not_found"


class ConflictError(AppError):

    status_code = 409

    error_code = "conflict"


class RateLimitError(AppError):

    status_code = 429

    error_code = "rate_limit_exceeded"
