from functools import lru_cache

from sqlalchemy import or_

from app.extensions import db
from app.errors.exceptions import NotFoundError
from app.models.permissions import (
    Permission,
    RolePermission,
    UserPermission
)


class PermissionService:

    @staticmethod
    @lru_cache(maxsize=128)
    def get_all_permission_names():

        permissions = (
            db.session.query(
                Permission.permission_name
            ).order_by(
                Permission.module.asc(),
                Permission.permission_name.asc()
            ).all()
        )

        return {permission_name for (permission_name,) in permissions}

    @staticmethod
    @lru_cache(maxsize=128)
    def get_role_permissions(role_name, organization_id=None):

        if not role_name:
            return set()

        role_name = role_name.upper()

        query = (
            db.session.query(
                Permission.permission_name
            )
            .join(RolePermission)
            .filter(
                RolePermission.role_name == role_name
            )
        )

        if organization_id is not None:
            query = query.filter(
                or_(
                    RolePermission.organization_id == None,
                    RolePermission.organization_id == organization_id
                )
            )
        else:
            query = query.filter(
                RolePermission.organization_id == None
            )

        permissions = query.order_by(
            Permission.module.asc(),
            Permission.permission_name.asc()
        ).all()

        return {permission_name for (permission_name,) in permissions}

    @staticmethod
    def clear_caches():

        PermissionService.get_role_permissions.cache_clear()
        PermissionService.get_all_permission_names.cache_clear()
        PermissionService.get_user_permission_overrides.cache_clear()

    @staticmethod
    @lru_cache(maxsize=256)
    def get_user_permission_overrides(user_id, organization_id=None):

        if not user_id:
            return {}

        query = (
            UserPermission.query
            .join(Permission)
            .filter(UserPermission.user_id == user_id)
        )

        if organization_id is not None:
            query = query.filter(
                or_(
                    UserPermission.organization_id == organization_id,
                    UserPermission.organization_id == None
                )
            )
        else:
            query = query.filter(
                UserPermission.organization_id == None
            )

        overrides = {}

        for override in query.all():
            if override.permission:
                overrides[override.permission.permission_name] = (
                    override.is_allowed
                )

        return overrides

  
    @staticmethod
    def _resolve_base_user(user):

        if user is None:
            return None

        if hasattr(user, "user") and getattr(user, "user") is not None:
            return user.user

        return user

    @staticmethod
    def resolve_user_permissions(user):

        user = PermissionService._resolve_base_user(user)

        if user is None:
            return set()

        if getattr(user, "is_super_admin", False):
            return PermissionService.get_all_permission_names()

        role_name = getattr(user, "effective_role", None) or getattr(user, "role", None)

        if role_name is None:
            role_name = user.__class__.__name__.upper()

            if role_name == "ADMIN":
                role_name = "ADMIN"
            elif role_name == "VOTER":
                role_name = "VOTER"
            elif role_name == "CANDIDATE":
                role_name = "CANDIDATE"
            elif role_name == "USER":
                role_name = "USER"

        organization_id = getattr(user, "organization_id", None)

        permissions = set(
            PermissionService.get_role_permissions(
                role_name,
                organization_id
            )
        )

        user_id = getattr(user, "user_id", None)

        if user_id:
            overrides = PermissionService.get_user_permission_overrides(
                user_id,
                organization_id
            )

            for permission_name, is_allowed in overrides.items():
                if is_allowed:
                    permissions.add(permission_name)
                else:
                    permissions.discard(permission_name)

        return permissions

    @staticmethod
    def user_has_permission(user, permission_name):

        if not permission_name:
            return False

        return (
            permission_name in PermissionService.resolve_user_permissions(user)
        )
