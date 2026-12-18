from datetime import timedelta
from threading import Thread

from flask import (
    current_app,
    url_for
)

from flask_jwt_extended import (
    create_access_token
)

try:
    from flask_mail import Message
except ImportError:
    Message = None

from app.extensions import mail
from app.utils.logger import logger


# =====================================
# Mail Service
# =====================================

class MailService:

    # =================================
    # Check Mail Availability
    # =================================

    @staticmethod
    def is_mail_enabled():
        return (
            current_app.config.get("MAIL_ENABLED")
            and mail
            and Message
        )

    # =================================
    # Build URL Helpers
    # =================================

    @staticmethod
    def _get_server_config():
        """Get server configuration or raise clear exception."""
        server_name = current_app.config.get("SERVER_NAME")
        if not server_name:
            raise RuntimeError(
                "SERVER_NAME not configured in Flask config. "
                "Cannot build absolute URLs for emails."
            )
        scheme = current_app.config.get("PREFERRED_URL_SCHEME", "http")
        return server_name, scheme

    @staticmethod
    def _build_url_string(endpoint, **values):
        """
        Build absolute URL outside of request context.
        Used in async/background tasks.
        
        Raises:
            RuntimeError: If SERVER_NAME is not configured or URL building fails
        """
        server_name, scheme = MailService._get_server_config()

        try:
            path = url_for(endpoint, **values)
        except RuntimeError as e:
            raise RuntimeError(
                f"Could not build path for endpoint '{endpoint}': {e}"
            ) from e

        return f"{scheme}://{server_name}{path}"

    @staticmethod
    def _build_url(endpoint, external=True, **values):
        """
        Build URL - works in request context.
        Falls back to _build_url_string for outside request context.
        
        Returns:
            str: The built URL
            
        Raises:
            RuntimeError: If URL building fails in both contexts
        """
        try:
            # Try normal url_for (works in request context)
            return url_for(endpoint, **values)
        except RuntimeError:
            # Outside request context - use manual builder
            if external:
                return MailService._build_url_string(endpoint, **values)
            else:
                raise RuntimeError(
                    f"Cannot build non-external URL for '{endpoint}' "
                    "outside request context. Use external=True for absolute URLs."
                )

    @staticmethod
    def _safe_build_url(endpoint, external=True, **values):
        """
        Safe version that returns None on failure instead of raising.
        Use this when you want to gracefully handle URL building failures.
        """
        try:
            return MailService._build_url(endpoint, external, **values)
        except RuntimeError as e:
            logger.error(f"URL building failed for {endpoint}: {e}")
            return None

    # =================================
    # Build Voter Password Message
    # =================================

    @staticmethod
    def build_voter_password_message(voter, password, poll, login_url, dashboard_url):
        voter_name, voter_email = MailService._resolve_voter(voter)

        # Validate URLs before building message
        if not login_url or not dashboard_url:
            raise RuntimeError("Cannot build email: missing login or dashboard URL")

        subject = "Your PollManager Voter Account"

        body = (
            f"Hello {voter_name},\n\n"
            f"Your voter account has been created for the poll:\n\n"
            f"{poll.title}\n\n"
            f"Login Email: {voter_email}\n"
            f"Temporary Password: {password}\n\n"
            "IMPORTANT:\n"
            "Please login and change your password immediately.\n\n"
            "Password Rules:\n"
            "- Minimum 8 characters\n"
            "- Uppercase required\n"
            "- Lowercase required\n"
            "- Number required\n\n"
            f"Login URL:\n{login_url}\n\n"
            f"Dashboard URL:\n{dashboard_url}\n\n"
            "If you did not expect this email please contact administrator.\n\n"
            "PollManager Team"
        )

        return Message(subject=subject, recipients=[voter_email], body=body)

    # =================================
    # Send Single Voter Mail
    # =================================

    @staticmethod
    def send_voter_password_mail(voter, password, poll):
        if not MailService.is_mail_enabled():
            return False

        try:
            login_url = MailService._build_url("pages.voter_login_page")
            dashboard_url = MailService._build_url("pages.voter_dashboard")

            message = MailService.build_voter_password_message(
                voter, password, poll, login_url, dashboard_url
            )
            mail.send(message)
            return True

        except Exception as error:
            _, voter_email = MailService._resolve_voter(voter)
            logger.warning(f"Failed to send voter mail to {voter_email}: {error}")
            return False

    # =================================
    # Create Password Setup Token
    # =================================

    @staticmethod
    def create_role_password_setup_token(identity, role, email, expires_hours=1):
        return create_access_token(
            identity=str(identity),
            additional_claims={
                "role": role,
                "purpose": "PASSWORD_SETUP",
                "email": email
            },
            expires_delta=timedelta(hours=expires_hours)
        )

    @staticmethod
    def create_password_setup_token(voter, expires_hours=1):
        if isinstance(voter, dict):
            voter_id = voter.get("voter_id")
            email = voter.get("email")
        else:
            voter_id = voter.voter_id
            email = voter.email

        return MailService.create_role_password_setup_token(
            identity=voter_id,
            role="VOTER",
            email=email,
            expires_hours=expires_hours
        )

    # =================================
    # Send Role Password Setup Mail
    # =================================

    @staticmethod
    def send_role_password_setup_mail(
        recipient_name,
        recipient_email,
        token,
        role_label,
        setup_endpoint,
        login_endpoint
    ):
        if not MailService.is_mail_enabled():
            return False

        try:
            setup_url = MailService._build_url(setup_endpoint, token=token, _external=True)
            login_url = MailService._build_url(login_endpoint, _external=True)

            message = Message(
                subject=f"Set Up Your PollManager {role_label.title()} Password",
                recipients=[recipient_email],
                body=(
                    f"Hello {recipient_name},\n\n"
                    f"A password setup request was received for your {role_label} account.\n\n"
                    f"Set password link:\n{setup_url}\n\n"
                    "This link expires in one hour. "
                    "If you did not request this, please ignore this email.\n\n"
                    f"Login URL:\n{login_url}\n\n"
                    "PollManager Team"
                )
            )

            mail.send(message)
            return True

        except Exception as error:
            logger.warning(
                "Failed to send %s password setup mail to %s: %s",
                role_label, recipient_email, error
            )
            return False

    # =================================
    # Build Voter Password Setup Message
    # =================================

    @staticmethod
    def build_voter_password_setup_message(voter, token, poll=None):
        subject = "Set Up Your PollManager Password"

        setup_url = MailService._build_url(
            "pages.voter_setup_password_page",
            token=token,
            _external=True
        )

        voter_name, voter_email = MailService._resolve_voter(voter)

        body = (
            f"Hello {voter_name},\n\n"
            "A password setup request was received for your voter account. "
            "Please click the link below to choose a secure password:\n\n"
            f"{setup_url}\n\n"
            "This link will expire in one hour. "
            "If you did not request this, please ignore this message.\n\n"
        )

        if poll:
            if isinstance(poll, dict):
                poll_title = poll.get("title")
                poll_description = poll.get("description")
            else:
                poll_title = poll.title
                poll_description = poll.description

            body += (
                f"Poll: {poll_title}\n"
                f"Description: {poll_description or 'No description'}\n\n"
            )

        login_url = MailService._build_url("pages.voter_login_page")

        body += (
            "After setting your password, you can log in as a voter at:\n"
            f"{login_url}\n\n"
            "PollManager Team"
        )

        return Message(subject=subject, recipients=[voter_email], body=body)

    # =================================
    # Send Password Setup Mail
    # =================================

    @staticmethod
    def send_voter_password_setup_mail(voter, token, poll=None):
        if not MailService.is_mail_enabled():
            return False

        try:
            message = MailService.build_voter_password_setup_message(voter, token, poll)
            mail.send(message)
            return True

        except Exception as error:
            _, voter_email = MailService._resolve_voter(voter)
            logger.warning(f"Failed to send password setup mail to {voter_email}: {error}")
            return False

    # =================================
    # Send Bulk Password Setup Mails
    # =================================

    @staticmethod
    def send_bulk_voter_password_setup_mails(mail_queue, poll=None):
        if not MailService.is_mail_enabled():
            return {"sent": 0, "failed": len(mail_queue)}

        sent = 0
        failed = 0

        try:
            with mail.connect() as connection:
                for item in mail_queue:
                    voter = item.get("voter")
                    try:
                        token = MailService.create_password_setup_token(voter)
                        message = MailService.build_voter_password_setup_message(voter, token, poll)
                        connection.send(message)
                        sent += 1
                    except Exception as error:
                        failed += 1
                        try:
                            _, voter_email = MailService._resolve_voter(voter)
                        except Exception:
                            voter_email = "unknown"
                        logger.warning(f"Failed sending password setup mail to {voter_email}: {error}")

        except Exception as error:
            logger.error(f"SMTP connection failed: {error}")
            failed = len(mail_queue)

        logger.info(f"Bulk password setup mail completed. Sent={sent}, Failed={failed}")
        return {"sent": sent, "failed": failed}

    # =================================
    # Resolve Voter Data
    # =================================

    @staticmethod
    def _resolve_voter(voter):
        if isinstance(voter, dict):
            return (voter.get("name"), voter.get("email"))
        return (voter.name, voter.email)

    # =================================
    # Background Bulk Email Sending
    # =================================

    @staticmethod
    def _background_send_bulk_password_setup_mails(app, mail_queue, poll=None):
        with app.app_context():
            MailService.send_bulk_voter_password_setup_mails(mail_queue, poll)

    @staticmethod
    def send_bulk_voter_password_setup_mails_async(mail_queue, poll=None):
        if not MailService.is_mail_enabled():
            logger.info("Mail disabled: bulk password setup emails skipped")
            return

        app = current_app._get_current_object()
        thread = Thread(
            target=MailService._background_send_bulk_password_setup_mails,
            args=(app, mail_queue, poll),
            daemon=True
        )
        thread.start()

    # =================================
    # Send Forced Password Change Mail
    # =================================

    @staticmethod
    def send_forced_password_change_email(voter):
        if not MailService.is_mail_enabled():
            return False

        try:
            dashboard_url = url_for("pages.voter_dashboard", _external=True)

            subject = "Complete Your Profile Setup - Change Password"

            body = (
                f"Hello {voter.name},\n\n"
                "You have successfully logged in.\n\n"
                "Please change your temporary password to continue.\n\n"
                f"Dashboard URL:\n{dashboard_url}\n\n"
                "Password Rules:\n"
                "- Minimum 8 characters\n"
                "- Uppercase required\n"
                "- Lowercase required\n"
                "- Number required\n\n"
                "PollManager Team"
            )

            message = Message(subject=subject, recipients=[voter.email], body=body)
            mail.send(message)
            return True

        except Exception as error:
            logger.warning(f"Failed to send password change reminder to {voter.email}: {error}")
            return False