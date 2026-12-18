from functools import wraps

from flask_jwt_extended import (
    get_jwt,
    get_jwt_identity,
    verify_jwt_in_request
)

from app.errors.exceptions import (
    AuthorizationError,
    NotFoundError,
    ValidationError
)
from app.extensions import db
from app.utils.logger import logger

from app.models.user import User
from app.models.admin import Admin
from app.models.voter import Voter
from app.models.candidate import Candidate
from app.models.poll import Poll
from app.models.poll_voter import PollVoter
from app.models.party import Party
from app.models.vote import Vote
from app.models.vote_results import VoteResult


# =====================================
# Tenant Context Helpers
# =====================================

def _jwt_claims():

    verify_jwt_in_request()

    return get_jwt()


def current_identity():

    verify_jwt_in_request()

    return get_jwt_identity()


def current_role():

    claims = _jwt_claims()

    return claims.get("role")


def is_super_admin():

    return current_role() == "SUPER_ADMIN"


def current_user():

    identity = current_identity()

    if not identity:

        return None

    role = current_role()

    if role in {"ADMIN", "SUPER_ADMIN"}:

        user = db.session.get(User, int(identity))

        if user:
            return user

        return db.session.get(Admin, int(identity))

    if role == "VOTER":

        user = db.session.get(User, int(identity))

        if user:
            return user

        return db.session.get(Voter, int(identity))

    if role == "CANDIDATE":

        user = db.session.get(User, int(identity))

        if user:
            return user

        return db.session.get(Candidate, int(identity))

    if role == "USER":

        return db.session.get(User, int(identity))

    return None


def current_organization():

    claims = _jwt_claims()

    organization_id = claims.get("organization_id")

    if organization_id is not None:

        return organization_id

    if is_super_admin():

        return None

    user = current_user()

    if user is None:

        raise AuthorizationError(
            "Organization context is missing"
        )

    organization_id = getattr(user, "organization_id", None)

    if organization_id is None and isinstance(user, Candidate) and user.voter:
        return user.voter.organization_id

    return organization_id


def _tenant_safe_query(model):

    if is_super_admin():

        return model.query

    org_id = current_organization()

    if hasattr(model, "organization_id"):

        return model.query.filter(
            getattr(model, "organization_id") == org_id
        )

    if model is Candidate:

        return model.query.join(Voter).filter(
            Voter.organization_id == org_id
        )

    if model is PollVoter:

        return model.query.join(Poll).filter(
            Poll.organization_id == org_id
        )

    if model is Vote:

        return model.query.join(Poll).filter(
            Poll.organization_id == org_id
        )

    if model is Party:

        return model.query.join(Poll).filter(
            Poll.organization_id == org_id
        )

    if model is VoteResult:

        return model.query.join(Poll).filter(
            Poll.organization_id == org_id
        )

    return model.query


organization_query = _tenant_safe_query


def get_tenant_object_or_404(model, object_id):

    if object_id is None:

        raise ValidationError(
            "Missing resource identifier"
        )

    pk = model.__mapper__.primary_key[0]

    instance = _tenant_safe_query(model).filter(
        pk == object_id
    ).first()

    if not instance:

        raise NotFoundError(
            f"{model.__name__} not found"
        )

    return instance


def ensure_organization_access(instance):

    if is_super_admin():

        return

    organization_id = current_organization()

    if hasattr(instance, "organization_id"):

        if getattr(instance, "organization_id") == organization_id:

            return

    if isinstance(instance, Candidate):

        if instance.voter and instance.voter.organization_id == organization_id:

            return

    if isinstance(instance, PollVoter):

        if instance.poll and instance.poll.organization_id == organization_id:

            return

        if instance.voter and instance.voter.organization_id == organization_id:

            return

    if isinstance(instance, Vote):

        if instance.poll and instance.poll.organization_id == organization_id:

            return

    logger.warning(
        "Organization access denied for tenant resource", extra={
            "instance_type": type(instance).__name__,
            "instance_id": getattr(instance, "poll_id", None)
            or getattr(instance, "candidate_id", None)
            or getattr(instance, "voter_id", None)
            or getattr(instance, "vote_id", None)
        }
    )

    raise AuthorizationError(
        "Organization access denied"
    )


def organization_required(model=None, id_arg=None):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            if model and id_arg:

                object_id = kwargs.get(id_arg)

                if object_id is None:

                    raise ValidationError(
                        "Request resource identifier is missing"
                    )

                get_tenant_object_or_404(
                    model,
                    object_id
                )

            else:

                current_organization()

            return function(*args, **kwargs)

        return wrapper

    return decorator
