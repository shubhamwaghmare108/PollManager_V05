import os
import secrets
import string
from pathlib import Path

from werkzeug.utils import (
    secure_filename
)

from app.config import Config
from app.errors.exceptions import (
    ValidationError
)


PASSWORD_SPECIAL_CHARS = "!@#$%^&*_+-=[]{}|;:,.<>?"


def generate_random_password(length=12):

    length = max(
        int(length or 12),
        12
    )

    character_groups = [
        string.ascii_lowercase,
        string.ascii_uppercase,
        string.digits,
        PASSWORD_SPECIAL_CHARS
    ]

    password_chars = [
        secrets.choice(group)
        for group in character_groups
    ]

    all_chars = "".join(character_groups)

    password_chars.extend(
        secrets.choice(all_chars)
        for _ in range(length - len(password_chars))
    )

    secrets.SystemRandom().shuffle(
        password_chars
    )

    return "".join(password_chars)


def allowed_file(filename, allowed_extensions=None):

    if not filename or "." not in filename:

        return False

    allowed = (
        allowed_extensions
        or Config.ALLOWED_EXTENSIONS
    )

    extension = filename.rsplit(
        ".",
        1
    )[1].lower()

    return extension in {
        item.lower()
        for item in allowed
    }


def save_uploaded_file(file, upload_folder=None):

    if not file or not getattr(file, "filename", None):

        raise ValidationError(
            "No file provided"
        )

    filename = secure_filename(
        file.filename
    )

    if not filename:

        raise ValidationError(
            "Invalid file name"
        )

    folder = Path(
        upload_folder
        or Config.UPLOAD_FOLDER
    )

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    upload_path = folder / filename

    file.save(
        os.fspath(upload_path)
    )

    return os.fspath(upload_path)
