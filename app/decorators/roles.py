from functools import wraps

from flask import g
from flask_jwt_extended import (
    get_jwt,
    get_jwt_identity,
    verify_jwt_in_request
)

from app.utils.tenant import (
    current_user,
    current_organization,
    current_role,
    is_super_admin,
    organization_required
)
from app.errors.exceptions import (
    AuthorizationError
)
from app.services.permission_service import (
    PermissionService
)


from collections.abc import Iterable


def _normalize_items(*items):
    """Normalize input to a set of strings."""
    if len(items) == 1 and isinstance(items[0], (list, tuple, set)):
        items = items[0]
    elif len(items) == 1 and not isinstance(items[0], Iterable):
        items = [items[0]]
    return {str(item) for item in items if item is not None}


def role_required(*roles):

    allowed_roles = {
        role.upper()
        for role in _normalize_items(
            roles[0]
            if len(roles) == 1
            else roles
        )
        if role is not None
    }

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            current_role_name = (current_role() or "").upper()

            if current_role_name not in allowed_roles:

                allowed = ", ".join(
                    sorted(allowed_roles)
                )

                raise AuthorizationError(
                    f"{allowed} access required"
                )

            return function(*args, **kwargs)

        return wrapper

    return decorator


def current_identity():

    verify_jwt_in_request()

    return get_jwt_identity()


def current_permissions():

    verify_jwt_in_request()

    if hasattr(g, "current_permissions"):
        return g.current_permissions

    claims = get_jwt()
    permissions = set(claims.get("permissions", []) or [])

    if not permissions:
        user = current_user()
        permissions = PermissionService.resolve_user_permissions(user)

    g.current_permissions = permissions

    return permissions


def permission_required(*permissions, require_all=False):

    required_permissions = _normalize_items(
        permissions[0]
        if len(permissions) == 1
        else permissions
    )

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            if is_super_admin():
                return function(*args, **kwargs)

            user_permissions = current_permissions()

            if require_all:
                missing = required_permissions - user_permissions
                if missing:
                    raise AuthorizationError(
                        "Permission(s) required: "
                        + ", ".join(sorted(missing))
                    )
            else:
                if not user_permissions.intersection(required_permissions):
                    raise AuthorizationError(
                        "Permission required: "
                        + ", ".join(sorted(required_permissions))
                    )

            return function(*args, **kwargs)

        return wrapper

    return decorator


admin_required = role_required(
    "ADMIN",
    "SUPER_ADMIN"
)

voter_required = role_required("VOTER")

super_admin_required = role_required("SUPER_ADMIN")

candidate_required = role_required("CANDIDATE")
