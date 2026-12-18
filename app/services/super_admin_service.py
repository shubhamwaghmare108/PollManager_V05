from datetime import datetime

from werkzeug.security import (
    generate_password_hash
)

from app.errors.exceptions import (
    NotFoundError,
    ValidationError
)

from app.extensions import db

from app.models.admin import (
    Admin
)

from app.models.candidate import (
    Candidate
)

from app.models.organization import (
    Organization
)

from app.models.permissions import (
    Permission,
    RolePermission,
    UserPermission
)

from app.models.user import (
    User
)

from app.services.permission_service import (
    PermissionService
)

from app.models.poll import (
    Poll
)

from app.models.subscriptions import (
    Subscription
)

from app.models.voter import (
    Voter
)

from app.validators.validators import (
    validate_email,
    validate_required
)


class SuperAdminService:

    @staticmethod
    def _get_or_404(model, object_id, message):

        item = db.session.get(
            model,
            object_id
        )

        if not item:

            raise NotFoundError(message)

        return item


    @staticmethod
    def _parse_datetime(value, field_name):

        if isinstance(value, datetime):

            return value

        try:

            return datetime.fromisoformat(value)

        except (TypeError, ValueError):

            raise ValidationError(
                f"{field_name} must be an ISO datetime"
            )


    @staticmethod
    def dashboard():

        return {

            "organizations": Organization.query.count(),

            "admins": Admin.query.count(),

            "voters": Voter.query.count(),

            "polls": Poll.query.count(),

            "candidates": Candidate.query.count(),

            "subscriptions": Subscription.query.count()
        }


    @staticmethod
    def get_organizations():

        organizations = Organization.query.order_by(
            Organization.organization_id.desc()
        ).all()

        return [
            organization.to_dict()
            for organization in organizations
        ]


    @staticmethod
    def create_organization(data):

        validate_required(
            data.get("name"),
            "Organization name"
        )

        validate_required(
            data.get("slug"),
            "Organization slug"
        )

        if data.get("email"):

            validate_email(data["email"])

        organization = Organization(
            name=data.get("name"),
            slug=data.get("slug"),
            email=data.get("email"),
            phone=data.get("phone"),
            address=data.get("address"),
            logo_url=data.get("logo_url"),
            website=data.get("website"),
            subscription_plan=data.get(
                "subscription_plan",
                "FREE"
            ),
            max_voters=data.get("max_voters", 100),
            max_polls=data.get("max_polls", 5)
        )

        db.session.add(organization)
        db.session.commit()

        return organization.to_dict()


    @staticmethod
    def get_organization(organization_id):

        return (
            SuperAdminService
            ._get_or_404(
                Organization,
                organization_id,
                "Organization not found"
            )
            .to_dict()
        )


    @staticmethod
    def update_organization(organization_id, data):

        organization = SuperAdminService._get_or_404(
            Organization,
            organization_id,
            "Organization not found"
        )

        if data.get("email"):

            validate_email(data["email"])

        for field in [
            "name",
            "slug",
            "email",
            "phone",
            "address",
            "logo_url",
            "website",
            "subscription_plan",
            "max_voters",
            "max_polls",
            "is_active"
        ]:

            if field in data:

                setattr(
                    organization,
                    field,
                    data.get(field)
                )

        if "subscription_expires_at" in data:

            organization.subscription_expires_at = (
                SuperAdminService._parse_datetime(
                    data.get("subscription_expires_at"),
                    "subscription_expires_at"
                )
                if data.get("subscription_expires_at")
                else None
            )

        db.session.commit()

        return organization.to_dict()


    @staticmethod
    def deactivate_organization(organization_id):

        organization = SuperAdminService._get_or_404(
            Organization,
            organization_id,
            "Organization not found"
        )

        organization.is_active = False

        db.session.commit()

        return {
            "message": "Organization deactivated successfully"
        }


    @staticmethod
    def get_admins():

        admins = Admin.query.order_by(
            Admin.admin_id.desc()
        ).all()

        return [
            admin.to_dict()
            for admin in admins
        ]


    @staticmethod
    def create_admin(data):

        validate_required(
            data.get("username"),
            "Username"
        )

        validate_required(
            data.get("password"),
            "Password"
        )

        if data.get("email"):

            validate_email(data["email"])

        admin = Admin(
            organization_id=data.get("organization_id"),
            username=data.get("username"),
            email=data.get("email"),
            password_hash=generate_password_hash(
                data.get("password")
            ),
            is_super_admin=bool(
                data.get("is_super_admin", False)
            )
        )

        db.session.add(admin)
        db.session.commit()

        return admin.to_dict()


    @staticmethod
    def update_admin(admin_id, data):

        admin = SuperAdminService._get_or_404(
            Admin,
            admin_id,
            "Admin not found"
        )

        if data.get("email"):

            validate_email(data["email"])

        for field in [
            "organization_id",
            "username",
            "email",
            "is_active",
            "is_super_admin"
        ]:

            if field in data:

                setattr(
                    admin,
                    field,
                    data.get(field)
                )

        if data.get("password"):

            admin.set_password(
                data.get("password")
            )

        db.session.commit()

        return admin.to_dict()


    @staticmethod
    def get_subscriptions():

        subscriptions = Subscription.query.order_by(
            Subscription.subscription_id.desc()
        ).all()

        return [
            subscription.to_dict()
            for subscription in subscriptions
        ]


    @staticmethod
    def create_subscription(data):

        for field in [
            "organization_id",
            "plan_name",
            "amount",
            "starts_at",
            "expires_at"
        ]:

            validate_required(
                data.get(field),
                field
            )

        subscription = Subscription(
            organization_id=data.get("organization_id"),
            plan_name=data.get("plan_name"),
            billing_cycle=data.get(
                "billing_cycle",
                "MONTHLY"
            ),
            amount=data.get("amount"),
            currency=data.get("currency", "USD"),
            max_admins=data.get("max_admins", 1),
            max_voters=data.get("max_voters", 100),
            max_polls=data.get("max_polls", 5),
            max_storage_mb=data.get(
                "max_storage_mb",
                100
            ),
            features=data.get("features"),
            status=data.get("status", "ACTIVE"),
            starts_at=SuperAdminService._parse_datetime(
                data.get("starts_at"),
                "starts_at"
            ),
            expires_at=SuperAdminService._parse_datetime(
                data.get("expires_at"),
                "expires_at"
            ),
            auto_renew=bool(
                data.get("auto_renew", True)
            ),
            payment_provider=data.get(
                "payment_provider"
            ),
            provider_subscription_id=data.get(
                "provider_subscription_id"
            )
        )

        db.session.add(subscription)
        db.session.commit()

        return subscription.to_dict()


    @staticmethod
    def cancel_subscription(subscription_id):

        subscription = SuperAdminService._get_or_404(
            Subscription,
            subscription_id,
            "Subscription not found"
        )

        subscription.cancel()

        db.session.commit()

        return subscription.to_dict()


    @staticmethod
    def get_permissions():

        permissions = Permission.query.order_by(
            Permission.module.asc(),
            Permission.permission_name.asc()
        ).all()

        return [
            permission.to_dict()
            for permission in permissions
        ]


    @staticmethod
    def assign_role_permission(data):

        validate_required(
            data.get("role_name"),
            "Role name"
        )

        validate_required(
            data.get("permission_id"),
            "Permission ID"
        )

        role_permission = RolePermission(
            role_name=data.get("role_name"),
            permission_id=data.get("permission_id"),
            organization_id=data.get("organization_id")
        )

        db.session.add(role_permission)
        db.session.commit()

        PermissionService.clear_caches()

        return role_permission.to_dict()


    @staticmethod
    def assign_user_permission(data):

        validate_required(
            data.get("user_id"),
            "User ID"
        )

        validate_required(
            data.get("permission_id"),
            "Permission ID"
        )

        validate_required(
            data.get("is_allowed"),
            "Permission allowance"
        )

        user = db.session.get(
            User,
            data.get("user_id")
        )

        if not user:
            raise NotFoundError("User not found")

        permission = db.session.get(
            Permission,
            data.get("permission_id")
        )

        if not permission:
            raise NotFoundError("Permission not found")

        user_permission = UserPermission.query.filter_by(
            user_id=user.user_id,
            permission_id=permission.permission_id,
            organization_id=data.get("organization_id")
        ).first()

        if not user_permission:
            user_permission = UserPermission(
                user_id=user.user_id,
                permission_id=permission.permission_id,
                organization_id=data.get("organization_id"),
                is_allowed=bool(data.get("is_allowed"))
            )
            db.session.add(user_permission)
        else:
            user_permission.is_allowed = bool(data.get("is_allowed"))

        db.session.commit()

        PermissionService.clear_caches()

        return user_permission.to_dict()
