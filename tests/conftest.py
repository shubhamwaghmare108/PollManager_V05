import pytest

from app import create_app
from app.extensions import db
from app.models import (
    Admin,
    Candidate,
    Party,
    Poll,
    PollVoter,
    Vote,
    Voter
)


@pytest.fixture()
def app():

    # Tests use an in-memory database so they never mutate the developer's
    # local MySQL data while still exercising the real Flask app factory.
    app = create_app({

        "TESTING": True,

        "SECRET_KEY": "test-secret",

        "JWT_SECRET_KEY": (
            "test-jwt-secret-key-for-tests-32-chars"
        ),

        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",

        "MAIL_ENABLED": False,

        "MAIL_SUPPRESS_SEND": True,

        "WTF_CSRF_ENABLED": False
    })


    with app.app_context():

        db.create_all()

        yield app

        db.session.remove()

        db.drop_all()


@pytest.fixture()
def client(app):

    return app.test_client()


@pytest.fixture()
def seeded_poll(app):

    # A compact election fixture shared by result/password tests. Each test gets
    # a fresh database, so tests can safely change the poll state they need.
    with app.app_context():

        admin = Admin(
            username="admin"
        )

        admin.set_password(
            "adminpass"
        )

        voter = Voter(
            name="Rahul",
            email="rahul@example.com"
        )

        voter.set_password(
            "oldpass123"
        )

        poll = Poll(
            title="Campus Poll",
            description="Choose a representative",
            status="CLOSED",
            result_declared=True,
            admin=admin
        )

        party = Party(
            poll=poll,
            party_name="INC"
        )

        candidate = Candidate(
            poll=poll,
            party=party,
            candidate_name="Kavita",
            manifesto="Improve student facilities"
        )

        poll_voter = PollVoter(
            poll=poll,
            voter=voter,
            has_voted=True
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
            poll_voter,
            vote
        ])

        db.session.commit()


        return {

            "admin_id": admin.admin_id,

            "voter_id": voter.voter_id,

            "poll_id": poll.poll_id,

            "candidate_id": candidate.candidate_id
        }
