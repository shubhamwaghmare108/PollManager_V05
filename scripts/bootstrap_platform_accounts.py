import argparse
import os
import secrets
import sys
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from flask_jwt_extended import create_access_token

sys.path.append(
    os.path.dirname(
        os.path.dirname(__file__)
    )
)

from app import create_app
from app.extensions import db
from app.models.admin import Admin
from app.models.candidate import Candidate
from app.models.organization import Organization
from app.models.party import Party
from app.models.poll import Poll
from app.models.subscriptions import Subscription
from app.models.voter import Voter
from app.services.mail_service import MailService


def random_password():
    return secrets.token_urlsafe(12)


def resolve_base_url(app, explicit_base_url=None):
    if explicit_base_url:
        return explicit_base_url.rstrip("/")

    server_name = app.config.get("SERVER_NAME")
    scheme = app.config.get("PREFERRED_URL_SCHEME", "http")

    if server_name:
        return f"{scheme}://{server_name}"

    return "http://127.0.0.1:5000"


def get_or_create_organization(name, slug, email):
    organization = Organization.query.filter_by(slug=slug).first()

    if organization:
        return organization, False

    organization = Organization(
        name=name,
        slug=slug,
        email=email
    )
    db.session.add(organization)
    db.session.flush()
    return organization, True


def ensure_subscription(organization, plan_name):
    active_subscription = Subscription.query.filter_by(
        organization_id=organization.organization_id,
        status="ACTIVE"
    ).first()

    if active_subscription:
        return active_subscription, False

    starts_at = datetime.now(UTC).replace(tzinfo=None)
    expires_at = starts_at + timedelta(days=30)

    subscription = Subscription(
        organization_id=organization.organization_id,
        plan_name=plan_name,
        billing_cycle="MONTHLY",
        amount=Decimal("99.00"),
        currency="USD",
        max_admins=10,
        max_voters=10000,
        max_polls=200,
        max_storage_mb=2048,
        status="ACTIVE",
        starts_at=starts_at,
        expires_at=expires_at,
        auto_renew=True,
        payment_provider="manual"
    )
    db.session.add(subscription)
    return subscription, True


def get_or_create_super_admin(username, email):
    super_admin = Admin.query.filter_by(
        email=email,
        is_super_admin=True
    ).first()
    created = False
    temporary_password = None

    if not super_admin:
        super_admin = Admin(
            username=username,
            email=email,
            is_super_admin=True,
            is_active=True
        )
        temporary_password = random_password()
        super_admin.set_password(temporary_password)
        db.session.add(super_admin)
        db.session.flush()
        created = True

    return super_admin, created, temporary_password


def get_or_create_admin(username, email, organization_id):
    admin = Admin.query.filter_by(email=email).first()
    created = False
    temporary_password = None

    if not admin:
        admin = Admin(
            username=username,
            email=email,
            organization_id=organization_id,
            is_super_admin=False,
            is_active=True
        )
        temporary_password = random_password()
        admin.set_password(temporary_password)
        db.session.add(admin)
        db.session.flush()
        created = True
    else:
        if admin.organization_id != organization_id:
            admin.organization_id = organization_id

    return admin, created, temporary_password


def get_or_create_voter(name, email, organization_id):
    voter = Voter.query.filter_by(email=email).first()
    created = False
    temporary_password = None

    if not voter:
        voter = Voter(
            name=name,
            email=email,
            organization_id=organization_id,
            is_active=True,
            is_verified=True,
            password_change_required=True
        )
        temporary_password = random_password()
        voter.set_password(temporary_password)
        db.session.add(voter)
        db.session.flush()
        created = True
    else:
        if voter.organization_id != organization_id:
            voter.organization_id = organization_id

    return voter, created, temporary_password


def ensure_candidate_profile(voter, admin, organization_id):
    candidate = Candidate.query.filter_by(voter_id=voter.voter_id).first()

    if candidate:
        return candidate, None, None, False

    poll = Poll(
        title=f"Candidate Onboarding Poll ({voter.name})",
        description="Auto-created poll to attach candidate profile.",
        created_by=admin.admin_id,
        organization_id=organization_id,
        status="CREATED",
        result_declared=False
    )
    db.session.add(poll)
    db.session.flush()

    party = Party(
        poll_id=poll.poll_id,
        party_name=f"{voter.name} Independent"
    )
    db.session.add(party)
    db.session.flush()

    candidate = Candidate(
        poll_id=poll.poll_id,
        party_id=party.party_id,
        voter_id=voter.voter_id,
        candidate_name=voter.name,
        manifesto="To be updated by candidate after first login.",
        is_approved=True,
        approved_by=admin.admin_id
    )
    db.session.add(candidate)
    db.session.flush()

    return candidate, poll, party, True


def generate_setup_links(base_url, super_admin, admin, voter):
    super_admin_token = MailService.create_role_password_setup_token(
        identity=str(super_admin.admin_id),
        role="SUPER_ADMIN",
        email=super_admin.email
    )
    admin_token = create_access_token(
        identity=str(admin.admin_id),
        additional_claims={
            "role": "ADMIN",
            "admin_id": admin.admin_id
        }
    )
    voter_token = MailService.create_role_password_setup_token(
        identity=str(voter.voter_id),
        role="VOTER",
        email=voter.email
    )
    candidate_token = MailService.create_role_password_setup_token(
        identity=str(voter.voter_id),
        role="CANDIDATE",
        email=voter.email
    )

    return {
        "super_admin": f"{base_url}/super-admin/setup-password/{super_admin_token}",
        "admin": f"{base_url}/admin/setup-password/{admin_token}",
        "voter": f"{base_url}/voter/setup-password/{voter_token}",
        "candidate": f"{base_url}/candidate/setup-password/{candidate_token}"
    }


def main():
    parser = argparse.ArgumentParser(
        description="Bootstrap platform owner, admin, voter, candidate and setup links."
    )
    parser.add_argument("--base-url", default=None, help="External base URL, e.g. https://poll.example.com")
    parser.add_argument("--org-name", default="PollManager Demo Organization")
    parser.add_argument("--org-slug", default="pollmanager-demo-org")
    parser.add_argument("--org-email", default="org-owner@example.com")
    parser.add_argument("--super-admin-username", default="platform_owner")
    parser.add_argument("--super-admin-email", default="platform-owner@example.com")
    parser.add_argument("--admin-username", default="org_admin")
    parser.add_argument("--admin-email", default="org-admin@example.com")
    parser.add_argument("--voter-name", default="Demo Voter")
    parser.add_argument("--voter-email", default="demo-voter@example.com")
    parser.add_argument("--plan-name", default="PRO")
    args = parser.parse_args()

    app = create_app()

    with app.app_context():
        base_url = resolve_base_url(app, args.base_url)

        organization, organization_created = get_or_create_organization(
            name=args.org_name,
            slug=args.org_slug,
            email=args.org_email
        )

        subscription, subscription_created = ensure_subscription(
            organization=organization,
            plan_name=args.plan_name
        )

        super_admin, super_admin_created, super_admin_temp_password = get_or_create_super_admin(
            username=args.super_admin_username,
            email=args.super_admin_email
        )

        admin, admin_created, admin_temp_password = get_or_create_admin(
            username=args.admin_username,
            email=args.admin_email,
            organization_id=organization.organization_id
        )

        voter, voter_created, voter_temp_password = get_or_create_voter(
            name=args.voter_name,
            email=args.voter_email,
            organization_id=organization.organization_id
        )

        candidate, poll, party, candidate_created = ensure_candidate_profile(
            voter=voter,
            admin=admin,
            organization_id=organization.organization_id
        )

        db.session.commit()

        links = generate_setup_links(
            base_url=base_url,
            super_admin=super_admin,
            admin=admin,
            voter=voter
        )

        print("=" * 70)
        print("PLATFORM BOOTSTRAP COMPLETE")
        print("=" * 70)
        print(f"Base URL: {base_url}")
        print("")
        print("Role model:")
        print("- Super Admin = platform owner (creates admins, manages subscriptions)")
        print("- Admin = organization operator")
        print("- Candidate = special voter profile linked to voter account")
        print("")
        print(f"Organization: {organization.name} (slug={organization.slug})")
        print(f"Organization status: {'created' if organization_created else 'existing'}")
        print(f"Subscription status: {'created' if subscription_created else 'existing'} | plan={subscription.plan_name}")
        print("")
        print(f"Super Admin: {super_admin.username} <{super_admin.email}> [{ 'created' if super_admin_created else 'existing' }]")
        print(f"Admin: {admin.username} <{admin.email}> [{ 'created' if admin_created else 'existing' }]")
        print(f"Voter: {voter.name} <{voter.email}> [{ 'created' if voter_created else 'existing' }]")
        print(f"Candidate Profile: candidate_id={candidate.candidate_id} [{ 'created' if candidate_created else 'existing' }]")
        if candidate_created:
            print(f"Candidate Poll: poll_id={poll.poll_id}, party_id={party.party_id}")
        print("")
        print("External setup links:")
        print(f"- Super Admin setup link: {links['super_admin']}")
        print(f"- Admin setup link: {links['admin']}")
        print(f"- Voter setup link: {links['voter']}")
        print(f"- Candidate setup link: {links['candidate']}")
        print("")
        print("Temporary passwords (only for newly created accounts):")
        print(f"- Super Admin temp password: {super_admin_temp_password or '<unchanged>'}")
        print(f"- Admin temp password: {admin_temp_password or '<unchanged>'}")
        print(f"- Voter/Candidate temp password: {voter_temp_password or '<unchanged>'}")
        print("=" * 70)


if __name__ == "__main__":
    main()
