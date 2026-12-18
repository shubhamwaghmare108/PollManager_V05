from flask_jwt_extended import (
    create_access_token,
    decode_token,
    get_jwt,
    get_jwt_identity
)

from app.extensions import db
from app.models.constants import MIN_PASSWORD_LENGTH
from app.models.admin import Admin
from app.models.user import User
from app.models.voter import Voter
from app.models.candidate import Candidate

from app.services.mail_service import MailService

from app.errors.exceptions import (
    AuthorizationError,
    NotFoundError,
    ValidationError
)


class PasswordService:

    ROLE_MODEL_MAP = {
        "ADMIN": Admin,
        "SUPER_ADMIN": Admin,
        "VOTER": Voter,
        "CANDIDATE": Candidate,
        "USER": User
    }

    # =================================
    # Get Current User
    # =================================

    @staticmethod
    def get_current_user():

        user_id = get_jwt_identity()

        claims = get_jwt()

        role = claims.get("role")

        if role == "CANDIDATE":
            user = db.session.get(User, user_id)
            if user:
                return user
            candidate = db.session.get(Candidate, user_id)
            if candidate:
                return candidate

        if role == "ADMIN" or role == "SUPER_ADMIN":
            user = db.session.get(User, user_id)
            if user:
                return user
            return db.session.get(Admin, user_id)

        if role == "VOTER":
            user = db.session.get(User, user_id)
            if user:
                return user
            return db.session.get(Voter, user_id)

        if role == "USER":
            user = db.session.get(User, user_id)
            if user:
                return user

        raise AuthorizationError(
            "Invalid user role"
        )


    @staticmethod
    def _password_user(user):

        if isinstance(user, Candidate):

            return user.voter

        return user


    @staticmethod
    def _user_role(user):

        if isinstance(user, User):
            if user.is_super_admin:
                return "SUPER_ADMIN"
            if user.is_candidate:
                return "CANDIDATE"
            return user.role.upper()

        if isinstance(user, Admin):

            return "ADMIN"

        if isinstance(user, Voter):

            return "VOTER"

        if isinstance(user, Candidate):

            return "CANDIDATE"

        raise AuthorizationError(
            "Invalid user role"
        )


    @staticmethod
    def _user_identity(user):

        if isinstance(user, User):
            return user.user_id

        if isinstance(user, Admin):

            return user.admin_id

        if isinstance(user, Voter):

            return user.voter_id

        if isinstance(user, Candidate):

            return user.candidate_id

        raise AuthorizationError(
            "Invalid user role"
        )


    @staticmethod
    def _create_setup_token(user):

        password_user = PasswordService._password_user(user)

        if not password_user or not password_user.email:

            raise ValidationError(
                "User email is missing"
            )

        return create_access_token(

            identity=str(
                PasswordService._user_identity(user)
            ),

            additional_claims={

                "role": PasswordService._user_role(user),

                "purpose": "PASSWORD_SETUP",

                "email": password_user.email
            }
        )


    @staticmethod
    def _verify_setup_token(token):

        try:

            decoded = decode_token(token)

        except Exception:

            return None

        if decoded.get("purpose") != "PASSWORD_SETUP":

            return None

        role = decoded.get("role")

        if role == "CANDIDATE":
            user = db.session.get(User, decoded.get("sub"))
            if user:
                return user
            user = db.session.get(Candidate, decoded.get("sub"))
            return PasswordService._password_user(user)

        user_model = PasswordService.ROLE_MODEL_MAP.get(role)

        if not user_model:

            return None

        user = db.session.get(
            user_model,
            decoded.get("sub")
        )

        return PasswordService._password_user(user)

    # =================================
    # Validate Password Strength
    # =================================

    @staticmethod
    def validate_password_strength(password):

        if len(password) < MIN_PASSWORD_LENGTH:

            raise ValidationError(
                "Password must be at least 8 characters long"
            )

        if not any(char.isupper() for char in password):

            raise ValidationError(
                "Password must contain at least one uppercase letter"
            )

        if not any(char.islower() for char in password):

            raise ValidationError(
                "Password must contain at least one lowercase letter"
            )

        if not any(char.isdigit() for char in password):

            raise ValidationError(
                "Password must contain at least one number"
            )

    # =================================
    # Request Password Setup Link
    # =================================

    @staticmethod
    def request_password_setup():

        user = (
            PasswordService.get_current_user()
        )

        password_user = PasswordService._password_user(user)

        if not password_user or not password_user.email:

            raise ValidationError(
                "User email is missing"
            )

        token = (
            PasswordService._create_setup_token(
                user
            )
        )

        mail_sent = (
            MailService.send_voter_password_setup_mail(
                {
                    "name": getattr(
                        password_user,
                        "name",
                        getattr(password_user, "username", None)
                    ),
                    "email": password_user.email
                },
                token
            )
        )

        if not mail_sent:

            raise ValidationError(
                "Failed to send password setup email"
            )

        return {
            "message": (
                "Password setup link sent successfully"
            )
        }

    # =================================
    # Change Password
    # =================================

    @staticmethod
    def change_password(
        current_password,
        new_password,
        confirm_password
    ):

        user = (
            PasswordService.get_current_user()
        )

        # Validate current password

        password_user = PasswordService._password_user(user)

        if not password_user:

            raise NotFoundError(
                "User not found"
            )

        if not password_user.check_password(current_password):

            raise ValidationError(
                "Current password is incorrect"
            )

        # Validate confirmation password

        if new_password != confirm_password:

            raise ValidationError(
                "Passwords do not match"
            )

        # Prevent old password reuse

        if password_user.check_password(new_password):

            raise ValidationError(
                "New password must be different from current password"
            )

        # Validate password strength

        PasswordService.validate_password_strength(
            new_password
        )

        # Update password

        password_user.set_password(new_password)

        db.session.commit()

        return {
            "message": (
                "Password changed successfully"
            )
        }

    # =================================
    # Reset Password Using Token
    # =================================

    @staticmethod
    def reset_password(
        token,
        new_password,
        confirm_password
    ):

        user = (
            PasswordService._verify_setup_token(
                token
            )
        )

        if not user:

            raise ValidationError(
                "Invalid or expired token"
            )

        # Validate confirmation password

        if new_password != confirm_password:

            raise ValidationError(
                "Passwords do not match"
            )

        # Validate password strength

        PasswordService.validate_password_strength(
            new_password
        )

        # Prevent old password reuse

        if user.check_password(new_password):

            raise ValidationError(
                "New password must be different from old password"
            )

        # Update password

        user.set_password(new_password)

        db.session.commit()

        return {
            "message": (
                "Password reset successfully"
            )
        }
