from flask_jwt_extended import (
    create_access_token,
    decode_token
)
from app.extensions import db
from app.models.admin import (
    Admin
)
from app.models.user import (
    User
)
from app.models.voter import (
    Voter
)
from app.models.candidate import (
    Candidate
)
from app.services.permission_service import (
    PermissionService
)

from app.errors.exceptions import (
    AuthenticationError,
    ValidationError,
    NotFoundError
)

from app.services.mail_service import (
    MailService
)

from app.validators.validators import (
    validate_required,
    validate_email,
    validate_password
)


# =====================================
# Authentication Service
# =====================================

class AuthService:

    # =================================
    # Internal Helpers
    # =================================

    @staticmethod
    def _create_jwt_token(identity, role, permissions=None, email=None, username=None, organization_id=None, candidate_id=None, is_super_admin=False):

        additional_claims = {
            "role": role,
            "is_super_admin": is_super_admin,
        }

        if permissions is not None:
            additional_claims["permissions"] = sorted(set(permissions))

        if email:
            additional_claims["email"] = email

        if username:
            additional_claims["username"] = username

        if organization_id is not None:
            additional_claims["organization_id"] = organization_id

        if candidate_id is not None:
            additional_claims["candidate_id"] = candidate_id

        return create_access_token(
            identity=str(identity),
            additional_claims=additional_claims
        )

    @staticmethod
    def _find_user_by_username(username):

        if not username:
            return None

        return User.query.filter_by(
            username=username,
            role="ADMIN"
        ).first()

    @staticmethod
    def _find_user_by_email(email, role_hint=None):

        if not email:
            return None

        query = User.query.filter_by(
            email=email
        )

        if role_hint:
            query = query.filter_by(role=role_hint)

        return query.first()


    # =================================
    # Admin Login
    # =================================

    @staticmethod
    def admin_login(data):

        username = data.get("username")
        password = data.get("password")

        validate_required(username, "Username")
        validate_required(password, "Password")

        user = AuthService._find_user_by_username(username)

        if user and user.check_password(password):
            token = AuthService._create_jwt_token(
                identity=user.user_id,
                role=("SUPER_ADMIN" if user.is_super_admin else "ADMIN"),
                permissions=PermissionService.resolve_user_permissions(user),
                username=user.username,
                email=user.email,
                organization_id=user.organization_id,
                is_super_admin=user.is_super_admin
            )

            return {
                "token": token,
                "admin": user.to_dict(),
                "role": "SUPER_ADMIN" if user.is_super_admin else "ADMIN"
            }

        admin = Admin.query.filter_by(username=username).first()

        if not admin or not admin.check_password(password):
            raise AuthenticationError("Invalid username or password")

        token = AuthService._create_jwt_token(
            identity=admin.admin_id,
            role=("SUPER_ADMIN" if admin.is_super_admin else "ADMIN"),
            permissions=PermissionService.resolve_user_permissions(admin),
            username=admin.username,
            email=admin.email,
            organization_id=admin.organization_id,
            is_super_admin=admin.is_super_admin
        )

        return {
            "token": token,
            "admin": admin.to_dict(),
            "role": "SUPER_ADMIN" if admin.is_super_admin else "ADMIN"
        }


    # =================================
    # Voter Login
    # =================================

    @staticmethod
    def voter_login(data):

        email = data.get("email")
        password = data.get("password")

        validate_required(email, "Email")
        validate_required(password, "Password")

        user = AuthService._find_user_by_email(email, role_hint="VOTER")

        if user and user.check_password(password):
            token = AuthService._create_jwt_token(
                identity=user.user_id,
                role="VOTER",
                permissions=PermissionService.resolve_user_permissions(user),
                email=user.email,
                organization_id=user.organization_id
            )

            user_data = user.to_dict()
            user_data["password_change_required"] = user.password_change_required

            return {
                "token": token,
                "voter": user_data,
                "role": "VOTER"
            }

        voter = Voter.query.filter_by(email=email).first()

        if not voter or not voter.check_password(password):
            raise AuthenticationError("Invalid email or password")

        token = AuthService._create_jwt_token(
            identity=voter.voter_id,
            role="VOTER",
            permissions=PermissionService.resolve_user_permissions(voter),
            email=voter.email,
            organization_id=voter.organization_id
        )

        voter_data = voter.to_dict()
        voter_data["password_change_required"] = voter.password_change_required

        return {
            "token": token,
            "voter": voter_data,
            "role": "VOTER"
        }


    # =================================
    # Candidate Login
    # =================================

    @staticmethod
    def candidate_login(data):

        email = data.get("email")
        password = data.get("password")

        validate_required(email, "Email")
        validate_required(password, "Password")

        user = AuthService._find_user_by_email(email, role_hint="VOTER")

        if user and user.check_password(password) and user.is_candidate:
            candidate = user.voter.candidate_profile
            token = AuthService._create_jwt_token(
                identity=candidate.candidate_id,
                role="CANDIDATE",
                permissions=PermissionService.resolve_user_permissions(candidate),
                email=user.email,
                organization_id=user.organization_id,
                candidate_id=candidate.candidate_id
            )

            return {
                "token": token,
                "candidate": candidate.to_dict()
            }

        voter = Voter.query.filter_by(email=email).first()

        if not voter or not voter.check_password(password):
            raise AuthenticationError("Invalid email or password")

        candidate = voter.candidate_profile

        if not candidate:
            raise AuthenticationError("Candidate profile not found")

        token = AuthService._create_jwt_token(
            identity=candidate.candidate_id,
            role="CANDIDATE",
            permissions=PermissionService.resolve_user_permissions(candidate),
            email=voter.email,
            organization_id=voter.organization_id,
            candidate_id=candidate.candidate_id
        )

        return {
            "token": token,
            "candidate": candidate.to_dict(),
            "role": "CANDIDATE",
            "role": "CANDIDATE"
        }

    @staticmethod
    def login(data):

        login_type = data.get("login_type")
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        validate_required(password, "Password")

        if login_type == "ADMIN" or username:
            return AuthService.admin_login(data)

        if login_type == "CANDIDATE":
            return AuthService.candidate_login(data)

        return AuthService.voter_login(data)


    # =================================
    # Request Password Setup Link
    # =================================

    @staticmethod
    def request_password_setup(data):

        email = data.get("email")


        validate_required(
            email,
            "Email"
        )

        validate_email(
            email
        )


        voter = Voter.query.filter_by(
            email=email
        ).first()


        if not voter:

            raise NotFoundError(
                "Voter not found"
            )


        token = (
            MailService.create_password_setup_token(
                voter
            )
        )


        mail_sent = (
            MailService.send_voter_password_setup_mail(
                voter,
                token
            )
        )


        if not mail_sent:

            raise ValidationError(
                "Failed to send password setup email"
            )


        return {

            "message": (
                "Password setup link sent to your email"
            )
        }

    # =================================
    # Request Candidate Password Setup Link
    # =================================

    @staticmethod
    def request_candidate_password_setup(data):

        email = data.get("email")

        validate_required(
            email,
            "Email"
        )

        validate_email(
            email
        )

        voter = Voter.query.filter_by(
            email=email
        ).first()

        if not voter or not voter.candidate_profile:

            raise NotFoundError(
                "Candidate not found"
            )

        token = MailService.create_role_password_setup_token(
            identity=str(voter.voter_id),
            role="CANDIDATE",
            email=voter.email
        )

        mail_sent = MailService.send_role_password_setup_mail(
            recipient_name=voter.name,
            recipient_email=voter.email,
            token=token,
            role_label="candidate",
            setup_endpoint="pages.candidate_setup_password_page",
            login_endpoint="pages.candidate_login_page"
        )

        if not mail_sent:

            raise ValidationError(
                "Failed to send candidate password setup email"
            )

        return {
            "message": "Candidate password setup link sent to your email"
        }

    # =================================
    # Request Super Admin Password Setup Link
    # =================================

    @staticmethod
    def request_super_admin_password_setup(data):

        email = data.get("email")

        validate_required(
            email,
            "Email"
        )

        validate_email(
            email
        )

        super_admin = Admin.query.filter_by(
            email=email,
            is_super_admin=True
        ).first()

        if not super_admin:

            raise NotFoundError(
                "Super admin not found"
            )

        token = MailService.create_role_password_setup_token(
            identity=str(super_admin.admin_id),
            role="SUPER_ADMIN",
            email=super_admin.email
        )

        mail_sent = MailService.send_role_password_setup_mail(
            recipient_name=super_admin.username,
            recipient_email=super_admin.email,
            token=token,
            role_label="super admin",
            setup_endpoint="pages.super_admin_setup_password_page",
            login_endpoint="pages.admin_login_page"
        )

        if not mail_sent:

            raise ValidationError(
                "Failed to send super admin password setup email"
            )

        return {
            "message": "Super admin password setup link sent to your email"
        }


    # =================================
    # Complete Password Setup
    # =================================

    @staticmethod
    def setup_password(data):

        token = data.get("token")

        new_password = data.get("new_password")

        confirm_password = data.get("confirm_password")


        validate_required(
            token,
            "Password setup token"
        )

        validate_required(
            new_password,
            "New password"
        )

        validate_required(
            confirm_password,
            "Confirm password"
        )

        validate_password(
            new_password
        )


        if new_password != confirm_password:

            raise ValidationError(
                "New passwords do not match"
            )


        try:

            decoded = decode_token(
                token
            )

        except Exception:

            raise AuthenticationError(
                "Invalid or expired password setup token"
            )


        if decoded.get("purpose") != "PASSWORD_SETUP":

            raise AuthenticationError(
                "Invalid password setup token"
            )


        voter_id = decoded.get("sub")


        voter = db.session.get(
            Voter,
            voter_id
        )


        if not voter:

            raise NotFoundError(
                "Voter not found"
            )


        voter.set_password(
            new_password
        )
        voter.password_change_required = False

        db.session.commit()


        return {

            "message": (
                "Password setup completed successfully"
            )
        }

    # =================================
    # Complete Candidate Password Setup
    # =================================

    @staticmethod
    def setup_candidate_password(data):

        token = data.get("token")
        new_password = data.get("new_password")
        confirm_password = data.get("confirm_password")

        validate_required(token, "Password setup token")
        validate_required(new_password, "New password")
        validate_required(confirm_password, "Confirm password")
        validate_password(new_password)

        if new_password != confirm_password:

            raise ValidationError(
                "New passwords do not match"
            )

        try:
            decoded = decode_token(token)
        except Exception:
            raise AuthenticationError(
                "Invalid or expired password setup token"
            )

        if decoded.get("purpose") != "PASSWORD_SETUP" or decoded.get("role") != "CANDIDATE":

            raise AuthenticationError(
                "Invalid candidate password setup token"
            )

        voter = db.session.get(
            Voter,
            decoded.get("sub")
        )

        if not voter or not voter.candidate_profile:

            raise NotFoundError(
                "Candidate not found"
            )

        voter.set_password(new_password)
        voter.password_change_required = False
        db.session.commit()

        return {
            "message": "Candidate password setup completed successfully"
        }

    # =================================
    # Complete Super Admin Password Setup
    # =================================

    @staticmethod
    def setup_super_admin_password(data):

        token = data.get("token")
        new_password = data.get("new_password")
        confirm_password = data.get("confirm_password")

        validate_required(token, "Password setup token")
        validate_required(new_password, "New password")
        validate_required(confirm_password, "Confirm password")
        validate_password(new_password)

        if new_password != confirm_password:

            raise ValidationError(
                "New passwords do not match"
            )

        try:
            decoded = decode_token(token)
        except Exception:
            raise AuthenticationError(
                "Invalid or expired password setup token"
            )

        if decoded.get("purpose") != "PASSWORD_SETUP" or decoded.get("role") != "SUPER_ADMIN":

            raise AuthenticationError(
                "Invalid super admin password setup token"
            )

        super_admin = db.session.get(
            Admin,
            decoded.get("sub")
        )

        if not super_admin or not super_admin.is_super_admin:

            raise NotFoundError(
                "Super admin not found"
            )

        super_admin.set_password(new_password)
        db.session.commit()

        return {
            "message": "Super admin password setup completed successfully"
        }
