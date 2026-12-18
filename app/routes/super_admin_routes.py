from flask import (
    Blueprint,
    jsonify,
    request
)

from app.decorators.roles import (
    super_admin_required
)

from app.errors.exceptions import (
    ValidationError
)

from app.services.super_admin_service import (
    SuperAdminService
)


super_admin_bp = Blueprint(

    "super_admin",

    __name__,

    url_prefix="/super-admin/api"
)


def _json_body():

    data = request.get_json(silent=True)

    if not data:

        raise ValidationError(
            "Request body is required"
        )

    return data


@super_admin_bp.route(

    "/dashboard",

    methods=["GET"]
)
@super_admin_required
def dashboard():

    return jsonify({

        "success": True,

        "data": SuperAdminService.dashboard()
    })


@super_admin_bp.route(

    "/organizations",

    methods=["GET"]
)
@super_admin_required
def get_organizations():

    return jsonify({

        "success": True,

        "data": SuperAdminService.get_organizations()
    })


@super_admin_bp.route(

    "/organizations",

    methods=["POST"]
)
@super_admin_required
def create_organization():

    return jsonify({

        "success": True,

        "message": "Organization created successfully",

        "data": SuperAdminService.create_organization(
            _json_body()
        )
    })


@super_admin_bp.route(

    "/organizations/<int:organization_id>",

    methods=["GET"]
)
@super_admin_required
def get_organization(organization_id):

    return jsonify({

        "success": True,

        "data": SuperAdminService.get_organization(
            organization_id
        )
    })


@super_admin_bp.route(

    "/organizations/<int:organization_id>",

    methods=["PATCH"]
)
@super_admin_required
def update_organization(organization_id):

    return jsonify({

        "success": True,

        "message": "Organization updated successfully",

        "data": SuperAdminService.update_organization(
            organization_id,
            _json_body()
        )
    })


@super_admin_bp.route(

    "/organizations/<int:organization_id>/deactivate",

    methods=["POST"]
)
@super_admin_required
def deactivate_organization(organization_id):

    result = SuperAdminService.deactivate_organization(
        organization_id
    )

    return jsonify({

        "success": True,

        **result
    })


@super_admin_bp.route(

    "/admins",

    methods=["GET"]
)
@super_admin_required
def get_admins():

    return jsonify({

        "success": True,

        "data": SuperAdminService.get_admins()
    })


@super_admin_bp.route(

    "/admins",

    methods=["POST"]
)
@super_admin_required
def create_admin():

    return jsonify({

        "success": True,

        "message": "Admin created successfully",

        "data": SuperAdminService.create_admin(
            _json_body()
        )
    })


@super_admin_bp.route(

    "/admins/<int:admin_id>",

    methods=["PATCH"]
)
@super_admin_required
def update_admin(admin_id):

    return jsonify({

        "success": True,

        "message": "Admin updated successfully",

        "data": SuperAdminService.update_admin(
            admin_id,
            _json_body()
        )
    })


@super_admin_bp.route(

    "/subscriptions",

    methods=["GET"]
)
@super_admin_required
def get_subscriptions():

    return jsonify({

        "success": True,

        "data": SuperAdminService.get_subscriptions()
    })


@super_admin_bp.route(

    "/subscriptions",

    methods=["POST"]
)
@super_admin_required
def create_subscription():

    return jsonify({

        "success": True,

        "message": "Subscription created successfully",

        "data": SuperAdminService.create_subscription(
            _json_body()
        )
    })


@super_admin_bp.route(

    "/subscriptions/<int:subscription_id>/cancel",

    methods=["POST"]
)
@super_admin_required
def cancel_subscription(subscription_id):

    return jsonify({

        "success": True,

        "message": "Subscription cancelled successfully",

        "data": SuperAdminService.cancel_subscription(
            subscription_id
        )
    })


@super_admin_bp.route(

    "/permissions",

    methods=["GET"]
)
@super_admin_required
def get_permissions():

    return jsonify({

        "success": True,

        "data": SuperAdminService.get_permissions()
    })


@super_admin_bp.route(

    "/role-permissions",

    methods=["POST"]
)
@super_admin_required
def assign_role_permission():

    return jsonify({

        "success": True,

        "message": "Role permission assigned successfully",

        "data": SuperAdminService.assign_role_permission(
            _json_body()
        )
    })


@super_admin_bp.route(

    "/user-permissions",

    methods=["POST"]
)
@super_admin_required
def assign_user_permission():

    return jsonify({

        "success": True,

        "message": "User permission assigned successfully",

        "data": SuperAdminService.assign_user_permission(
            _json_body()
        )
    })
