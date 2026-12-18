from io import BytesIO

from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import Poll, Voter


def make_token(app, identity, role):

    # Build JWTs through Flask-JWT-Extended instead of hand-crafting headers.
    # That keeps tests aligned with the app's actual auth implementation.
    with app.app_context():

        claims = {
            "role": role
        }


        if role == "ADMIN":

            claims["username"] = "admin"

        else:

            claims["email"] = "rahul@example.com"


        return create_access_token(
            identity=str(identity),
            additional_claims=claims
        )


def test_missing_jwt_uses_app_response_shape(client):

    response = client.get(
        "/voter/api/polls"
    )


    assert response.status_code == 401
    assert response.get_json() == {
        "success": False,
        "message": "Authorization token is required"
    }


def test_voter_can_change_password(app, client, seeded_poll):

    token = make_token(
        app,
        seeded_poll["voter_id"],
        "VOTER"
    )

    response = client.post(
        "/voter/api/change-password",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "current_password": "oldpass123",
            "new_password": "newpass123",
            "confirm_password": "newpass123"
        }
    )


    assert response.status_code == 200
    assert response.get_json()["data"]["message"] == (
        "Password changed successfully"
    )


    with app.app_context():

        voter = db.session.get(
            Voter,
            seeded_poll["voter_id"]
        )

        assert voter.check_password(
            "newpass123"
        )


def test_voter_result_payload_contains_winner_and_summary(
    app,
    client,
    seeded_poll
):

    token = make_token(
        app,
        seeded_poll["voter_id"],
        "VOTER"
    )

    response = client.get(
        f"/voter/api/polls/{seeded_poll['poll_id']}/results",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    data = response.get_json()["data"]


    assert response.status_code == 200
    assert data["winner"]["candidate_name"] == "Kavita"
    assert data["winner"]["party_name"] == "INC"
    assert data["summary"]["total_votes"] == 1
    assert data["summary"]["total_eligible_voters"] == 1
    assert data["summary"]["turnout_percentage"] == 100
    assert data["candidates"][0]["rank"] == 1


def test_admin_csv_upload_reports_mail_counts_when_disabled(
    app,
    client,
    seeded_poll
):

    with app.app_context():

        poll = db.session.get(
            Poll,
            seeded_poll["poll_id"]
        )

        poll.status = "CREATED"
        poll.result_declared = False
        db.session.commit()


    token = make_token(
        app,
        seeded_poll["admin_id"],
        "ADMIN"
    )

    csv_data = (
        b"name,email\n"
        b"New Voter,new@example.com\n"
    )

    response = client.post(
        f"/admin/api/polls/{seeded_poll['poll_id']}/upload-voters",
        headers={
            "Authorization": f"Bearer {token}"
        },
        data={
            "file": (
                BytesIO(csv_data),
                "voters.csv"
            )
        },
        content_type="multipart/form-data"
    )

    data = response.get_json()["data"]


    assert response.status_code == 200
    assert data["inserted"] == 1
    assert data["skipped"] == 0
    assert data["email_sent"] == 0
    assert data["email_failed"] == 1


    with app.app_context():

        voter = Voter.query.filter_by(
            email="new@example.com"
        ).first()

        assert voter is not None
        assert voter.password_change_required is True


def test_admin_can_run_poll_lifecycle(app, client, seeded_poll):

    token = make_token(
        app,
        seeded_poll["admin_id"],
        "ADMIN"
    )

    headers = {
        "Authorization": f"Bearer {token}"
    }


    create_response = client.post(
        "/admin/api/polls",
        headers=headers,
        json={
            "title": "Lifecycle Poll",
            "description": "Exercise the admin flow"
        }
    )

    poll = create_response.get_json()["data"]
    poll_id = poll["poll_id"]


    party_response = client.post(
        f"/admin/api/polls/{poll_id}/parties",
        headers=headers,
        json={
            "party_name": "NCP"
        }
    )

    party = party_response.get_json()["data"]


    candidate_response = client.post(
        f"/admin/api/polls/{poll_id}/candidates",
        headers=headers,
        json={
            "candidate_name": "Asha",
            "party_id": party["party_id"],
            "manifesto": "Transparent student governance"
        }
    )


    start_response = client.post(
        f"/admin/api/polls/{poll_id}/start",
        headers=headers
    )

    stop_response = client.post(
        f"/admin/api/polls/{poll_id}/stop",
        headers=headers
    )

    declare_response = client.post(
        f"/admin/api/polls/{poll_id}/declare-result",
        headers=headers
    )


    assert create_response.status_code == 200
    assert party_response.status_code == 200
    assert candidate_response.status_code == 200
    assert start_response.get_json()["data"]["message"] == "Poll started"
    assert stop_response.get_json()["data"]["message"] == "Poll stopped"
    assert declare_response.get_json()["data"]["message"] == (
        "Result declared"
    )


    status_response = client.get(
        f"/admin/api/polls/{poll_id}/status",
        headers=headers
    )

    status = status_response.get_json()["data"]


    assert status["status"] == "CLOSED"
    assert status["result_declared"] is True
