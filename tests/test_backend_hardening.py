from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import (
    Admin,
    Organization,
    Voter,
    Poll,
    Candidate,
    Party,
    PollVoter,
    Vote
)


def super_admin_headers(app):

    with app.app_context():

        admin = Admin(
            username="hardening-root",
            email="hardening-root@example.com",
            is_super_admin=True
        )
        admin.set_password("Rootpass1")

        db.session.add(admin)
        db.session.commit()

        token = create_access_token(
            identity=str(admin.admin_id),
            additional_claims={
                "role": "SUPER_ADMIN"
            }
        )

    return {
        "Authorization": f"Bearer {token}"
    }


def test_malformed_json_returns_consistent_error(client):

    response = client.post(
        "/auth/admin/login",
        data="{bad json",
        content_type="application/json"
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False
    assert response.get_json()["message"] == "Request body is required"


def test_duplicate_database_constraint_returns_conflict(app, client):

    headers = super_admin_headers(app)

    payload = {
        "name": "Duplicate Org",
        "slug": "duplicate-org",
        "email": "duplicate@example.com"
    }

    first_response = client.post(
        "/super-admin/api/organizations",
        headers=headers,
        json=payload
    )

    second_response = client.post(
        "/super-admin/api/organizations",
        headers=headers,
        json=payload
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409
    assert second_response.get_json()["success"] is False
    assert second_response.get_json()["error_code"] == (
        "database_integrity_error"
    )


def test_voter_cannot_access_poll_from_another_organization(app, client):

    with app.app_context():

        org_a = Organization(
            name="Org A",
            slug="org-a"
        )

        org_b = Organization(
            name="Org B",
            slug="org-b"
        )

        voter = Voter(
            name="Cross Tenant Voter",
            email="cross-voter@example.com",
            organization=org_a
        )
        voter.set_password("SecurePass1")

        admin_b = Admin(
            username="orgb-admin",
            organization=org_b
        )
        admin_b.set_password("AdminPass1")

        poll_b = Poll(
            title="Org B Poll",
            description="Cross-tenant poll",
            status="ACTIVE",
            admin=admin_b,
            organization=org_b
        )

        db.session.add_all([
            org_a,
            org_b,
            voter,
            admin_b,
            poll_b
        ])
        db.session.commit()

        poll_id = poll_b.poll_id

        token = create_access_token(
            identity=str(voter.voter_id),
            additional_claims={
                "role": "VOTER",
                "organization_id": org_a.organization_id
            }
        )

    response = client.get(
        f"/voter/api/polls/{poll_id}/candidates",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.get_json()["success"] is False


def test_super_admin_can_access_other_organization_poll(app, client):

    with app.app_context():

        org_a = Organization(
            name="Org A",
            slug="org-a"
        )

        org_b = Organization(
            name="Org B",
            slug="org-b"
        )

        admin_b = Admin(
            username="orgb-admin",
            organization=org_b
        )
        admin_b.set_password("AdminPass1")

        poll_b = Poll(
            title="Org B Poll",
            description="Super admin poll",
            status="ACTIVE",
            admin=admin_b,
            organization=org_b
        )

        super_admin = Admin(
            username="super-admin",
            email="super-admin@example.com",
            is_super_admin=True
        )
        super_admin.set_password("Rootpass1")

        db.session.add_all([
            org_a,
            org_b,
            admin_b,
            poll_b,
            super_admin
        ])
        db.session.commit()

        poll_id = poll_b.poll_id

        token = create_access_token(
            identity=str(super_admin.admin_id),
            additional_claims={
                "role": "SUPER_ADMIN"
            }
        )

    response = client.get(
        f"/admin/api/polls/{poll_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True
    assert response.get_json()["data"]["poll_id"] == poll_b.poll_id


def test_404_response_shape_is_consistent(client):

    response = client.get(
        "/not-a-real-route"
    )

    assert response.status_code == 404
    assert response.get_json()["success"] is False
    assert response.get_json()["message"] == "The requested URL was not found on the server. If you entered the URL manually please check your spelling and try again."
