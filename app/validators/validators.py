import re

from app.errors.exceptions import (
    ValidationError
)
from app.models.constants import MIN_PASSWORD_LENGTH

EMAIL_PATTERN = re.compile(
    r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
)


def validate_required(

    value,

    field_name
):

    if value is None:

        raise ValidationError(
            f"{field_name} is required"
        )

    if isinstance(value, str) and not value.strip():

        raise ValidationError(
            f"{field_name} is required"
        )


def validate_email(email):

    validate_required(
        email,
        "Email"
    )

    if not isinstance(email, str):

        raise ValidationError(
            "Invalid email address"
        )

    if not EMAIL_PATTERN.match(email.strip()):

        raise ValidationError(
            "Invalid email address"
        )


def validate_password(password):

    validate_required(
        password,
        "Password"
    )

    if not isinstance(password, str):

        raise ValidationError(
            "Password must be a string"
        )

    if len(password) < MIN_PASSWORD_LENGTH:

        raise ValidationError(
            (
                "Password must contain "
                f"at least {MIN_PASSWORD_LENGTH} characters"
            )
        )


def validate_csv_file(filename):

    validate_required(
        filename,
        "CSV file"
    )

    if not isinstance(filename, str):

        raise ValidationError(
            "Only CSV files are allowed"
        )

    if not filename.lower().endswith(".csv"):

        raise ValidationError(
            "Only CSV files are allowed"
        )


def validate_poll_status(

    poll,

    allowed_status
):

    if not poll:

        raise ValidationError(
            "Poll is required"
        )

    if poll.status != allowed_status:

        raise ValidationError(

            f"Poll must be "

            f"{allowed_status}"
        )


def validate_choice(

    value,

    choices,

    field_name
):

    validate_required(
        value,
        field_name
    )

    if value not in choices:

        allowed = ", ".join(
            str(choice)
            for choice in choices
        )

        raise ValidationError(
            f"{field_name} must be one of: {allowed}"
        )


def validate_positive_int(

    value,

    field_name
):

    validate_required(
        value,
        field_name
    )

    try:

        number = int(value)

    except (TypeError, ValueError):

        raise ValidationError(
            f"{field_name} must be a positive integer"
        )

    if number <= 0:

        raise ValidationError(
            f"{field_name} must be a positive integer"
        )

    return number
