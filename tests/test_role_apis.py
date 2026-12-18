from datetime import UTC, datetime, timedelta

from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import (
    Admin,
    Candidate,
    Party,
    Poll,
    User,
    Voter
)
from app.models.organization import (
    Organization
)
from app.models.permissions import (
    Permission,
    RolePermission,
    UserPermission
)
from app.models.subscriptions import (
    Subscription
)
from app.models.vote import (
    Vote
)
from app.services.mail_service import (
    MailService
)
from app.services.permission_service import (
    PermissionService
)


def make_token(app, identity, role):

    with app.app_context():

        return create_access_token(
            identity=str(identity),
            additional_claims={
                "role": role
            }
        )


def seed_candidate_poll(app):

    with app.app_context():

        admin = Admin(
            username="role-admin",
            email="role-admin@example.com"
        )
        admin.set_password("Adminpass1")

        voter = Voter(
            name="Candidate User",
            email="candidate-role@example.com"
        )
        voter.set_password("Candidate1")

        poll = Poll(
            title="Role Poll",
            description="Role API coverage",
            status="CLOSED",
            result_declared=True,
            admin=admin
        )

        party = Party(
            poll=poll,
            party_name="Role Party"
        )

        candidate = Candidate(
            poll=poll,
            party=party,
            voter=voter,
            candidate_name="Candidate User",
            manifesto="Initial manifesto"
        )

        vote = Vote(
            poll=poll,
            voter=voter,
            candidate=candidate
        )

        db.session.add_all([
            admin,
            voter,
            poll,
            party,
            candidate,
            vote
        ])
        db.session.commit()

        return {
            "candidate_id": candidate.candidate_id,
            "candidate_email": voter.email,
            "poll_id": poll.poll_id
        }


def test_super_admin_can_manage_core_resources(app, client):

    with app.app_context():

        super_admin = Admin(
            username="root",
            email="root@example.com",
            is_super_admin=True
        )
        super_admin.set_password("Rootpass1")
        db.session.add(super_admin)
        db.session.commit()

        token = create_access_token(
            identity=str(super_admin.admin_id),
            additional_claims={
                "role": "SUPER_ADMIN"
            }
        )

    headers = {
        "Authorization": f"Bearer {token}"
    }

    org_response = client.post(
        "/super-admin/api/organizations",
        headers=headers,
        json={
            "name": "Acme Election",
            "slug": "acme-election",
            "email": "admin@acme.test"
        }
    )

    assert org_response.status_code == 200
    organization_id = org_response.get_json()["data"]["organization_id"]

    admin_response = client.post(
        "/super-admin/api/admins",
        headers=headers,
        json={
            "organization_id": organization_id,
            "username": "org-admin",
            "email": "org-admin@acme.test",
            "password": "Adminpass1"
        }
    )

    assert admin_response.status_code == 200
    assert admin_response.get_json()["data"]["organization_id"] == (
        organization_id
    )

    starts_at = datetime.now(UTC).replace(tzinfo=None)
    expires_at = starts_at + timedelta(days=30)

    subscription_response = client.post(
        "/super-admin/api/subscriptions",
        headers=headers,
        json={
            "organization_id": organization_id,
            "plan_name": "PRO",
            "amount": "99.00",
            "starts_at": starts_at.isoformat(),
            "expires_at": expires_at.isoformat()
        }
    )

    assert subscription_response.status_code == 200
    assert subscription_response.get_json()["data"]["plan_name"] == "PRO"

    dashboard_response = client.get(
        "/super-admin/api/dashboard",
        headers=headers
    )

    assert dashboard_response.status_code == 200
    assert dashboard_response.get_json()["data"]["organizations"] == 1

    with app.app_context():

        assert Organization.query.count() == 1
        assert Admin.query.count() == 2
        assert Subscription.query.count() == 1


def test_super_admin_can_assign_permissions(app, client):

    with app.app_context():

        super_admin = Admin(
            username="permission-root",
            is_super_admin=True
        )
        super_admin.set_password("Rootpass1")

        permission = Permission(
            permission_name="poll.read",
            module="polls"
        )

        db.session.add_all([
            super_admin,
            permission
        ])
        db.session.commit()

        token = create_access_token(
            identity=str(super_admin.admin_id),
            additional_claims={
                "role": "SUPER_ADMIN"
            }
        )
        permission_id = permission.permission_id

    response = client.post(
        "/super-admin/api/role-permissions",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "role_name": "ADMIN",
            "permission_id": permission_id
        }
    )

    assert response.status_code == 200
    assert response.get_json()["data"]["permission_id"] == permission_id

    with app.app_context():

        assert RolePermission.query.count() == 1


def test_super_admin_can_assign_user_permission(app, client):

    with app.app_context():

        super_admin = Admin(
            username="permission-root",
            is_super_admin=True
        )
        super_admin.set_password("Rootpass1")

        user = User(
            username="permission-user",
            email="permission-user@example.com",
            role="ADMIN"
        )
        user.set_password("Userpass1")

        permission = Permission(
            permission_name="poll.manage",
            module="polls"
        )

        db.session.add_all([
            super_admin,
            user,
            permission
        ])
        db.session.commit()

        token = create_access_token(
            identity=str(super_admin.admin_id),
            additional_claims={
                "role": "SUPER_ADMIN"
            }
        )

        user_id = user.user_id
        permission_id = permission.permission_id

    response = client.post(
        "/super-admin/api/user-permissions",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "user_id": user_id,
            "permission_id": permission_id,
            "is_allowed": True
        }
    )

    assert response.status_code == 200
    assert response.get_json()["data"]["permission_id"] == permission_id

    with app.app_context():

        from app.models.permissions import UserPermission

        assert UserPermission.query.count() == 1


def test_permission_service_applies_voter_user_overrides(app):

    with app.app_context():

        user = User(
            username="perm-user",
            email="perm-user@example.com",
            role="VOTER"
        )
        user.set_password("Userpass1")

        voter = Voter(
            name="Permission Voter",
            email="perm-user@example.com",
            user=user
        )
        voter.set_password("Userpass1")

        permission = Permission(
            permission_name="poll.view",
            module="polls"
        )

        db.session.add_all([
            user,
            voter,
            permission
        ])
        db.session.commit()

        role_permission = RolePermission(
            role_name="VOTER",
            permission_id=permission.permission_id
        )

        user_permission = UserPermission(
            user_id=user.user_id,
            permission_id=permission.permission_id,
            is_allowed=False
        )

        db.session.add_all([
            role_permission,
            user_permission
        ])
        db.session.commit()

        PermissionService.clear_caches()

        assert permission.permission_name not in (
            PermissionService.resolve_user_permissions(voter)
        )


def test_candidate_login_and_profile_flow(app, client):

    seed = seed_candidate_poll(app)

    login_response = client.post(
        "/auth/candidate/login",
        json={
            "email": seed["candidate_email"],
            "password": "Candidate1"
        }
    )

    assert login_response.status_code == 200
    token = login_response.get_json()["data"]["token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    profile_response = client.get(
        "/candidate/api/profile",
        headers=headers
    )

    assert profile_response.status_code == 200
    assert profile_response.get_json()["data"]["candidate_id"] == (
        seed["candidate_id"]
    )

    update_response = client.patch(
        "/candidate/api/profile",
        headers=headers,
        json={
            "manifesto": "Updated manifesto"
        }
    )

    assert update_response.status_code == 200
    assert update_response.get_json()["data"]["manifesto"] == (
        "Updated manifesto"
    )

    result_response = client.get(
        "/candidate/api/result",
        headers=headers
    )

    assert result_response.status_code == 200
    assert result_response.get_json()["data"]["total_votes"] == 1


def test_super_admin_can_access_admin_routes(app, client, seeded_poll):

    token = make_token(
        app,
        seeded_poll["admin_id"],
        "SUPER_ADMIN"
    )

    response = client.get(
        "/admin/api/polls",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_wrong_role_is_forbidden(client, app, seeded_poll):

    token = make_token(
        app,
        seeded_poll["voter_id"],
        "VOTER"
    )

    response = client.get(
        "/super-admin/api/dashboard",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403
    assert response.get_json()["success"] is False


def test_candidate_password_setup_flow(app, client, monkeypatch):

    seed = seed_candidate_poll(app)

    monkeypatch.setattr(
        MailService,
        "send_role_password_setup_mail",
        staticmethod(lambda **kwargs: True)
    )

    request_response = client.post(
        "/auth/candidate/request-password-setup",
        json={
            "email": seed["candidate_email"]
        }
    )

    assert request_response.status_code == 200
    assert request_response.get_json()["success"] is True

    with app.app_context():
        candidate = db.session.get(
            Candidate,
            seed["candidate_id"]
        )
        token = MailService.create_role_password_setup_token(
            identity=str(candidate.voter_id),
            role="CANDIDATE",
            email=seed["candidate_email"]
        )

    setup_response = client.post(
        "/auth/candidate/setup-password",
        json={
            "token": token,
            "new_password": "CandidateNew1",
            "confirm_password": "CandidateNew1"
        }
    )

    assert setup_response.status_code == 200
    assert setup_response.get_json()["success"] is True


def test_super_admin_password_setup_flow(app, client, monkeypatch):

    with app.app_context():
        super_admin = Admin(
            username="setup-root",
            email="setup-root@example.com",
            is_super_admin=True
        )
        super_admin.set_password("Rootpass1")
        db.session.add(super_admin)
        db.session.commit()
        super_admin_id = super_admin.admin_id

    monkeypatch.setattr(
        MailService,
        "send_role_password_setup_mail",
        staticmethod(lambda **kwargs: True)
    )

    request_response = client.post(
        "/auth/super-admin/request-password-setup",
        json={
            "email": "setup-root@example.com"
        }
    )

    assert request_response.status_code == 200
    assert request_response.get_json()["success"] is True

    with app.app_context():
        token = MailService.create_role_password_setup_token(
            identity=str(super_admin_id),
            role="SUPER_ADMIN",
            email="setup-root@example.com"
        )

    setup_response = client.post(
        "/auth/super-admin/setup-password",
        json={
            "token": token,
            "new_password": "RootNewPass1",
            "confirm_password": "RootNewPass1"
        }
    )

    assert setup_response.status_code == 200
    assert setup_response.get_json()["success"] is True
