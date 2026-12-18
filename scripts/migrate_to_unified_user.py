from app import create_app
from app.extensions import db
from app.models.admin import Admin
from app.models.voter import Voter
from app.models.user import User
from app.models.user_session import UserSession
from app.models.refresh_token import RefreshToken


app = create_app()


with app.app_context():
    db.create_all()

    migrated_admins = 0
    migrated_voters = 0
    migrated_sessions = 0
    migrated_refresh_tokens = 0

    for admin in Admin.query.filter(Admin.user_id.is_(None)).all():
        user = User(
            username=admin.username,
            email=admin.email or admin.username,
            full_name=admin.username,
            password_hash=admin.password_hash,
            role="ADMIN",
            is_super_admin=admin.is_super_admin,
            is_verified=True,
            password_change_required=False,
            last_login_at=admin.last_login_at,
            organization_id=admin.organization_id,
            is_active=admin.is_active
        )

        db.session.add(user)
        db.session.flush()

        admin.user_id = user.user_id
        migrated_admins += 1

    for voter in Voter.query.filter(Voter.user_id.is_(None)).all():
        user = User(
            username=None,
            email=voter.email,
            full_name=voter.name,
            password_hash=voter.password_hash,
            role="VOTER",
            is_super_admin=False,
            is_verified=voter.is_verified,
            password_change_required=voter.password_change_required,
            last_login_at=voter.last_login_at,
            organization_id=voter.organization_id,
            is_active=voter.is_active
        )

        db.session.add(user)
        db.session.flush()

        voter.user_id = user.user_id
        migrated_voters += 1

    for session in UserSession.query.filter(UserSession.user_id.is_(None)).all():
        if session.voter and session.voter.user_id:
            session.user_id = session.voter.user_id
            migrated_sessions += 1

    for refresh in RefreshToken.query.filter(RefreshToken.user_id.is_(None)).all():
        if refresh.voter and refresh.voter.user_id:
            refresh.user_id = refresh.voter.user_id
            migrated_refresh_tokens += 1

    db.session.commit()

    print(f"Migrated {migrated_admins} admin users")
    print(f"Migrated {migrated_voters} voter users")
    print(f"Updated {migrated_sessions} user sessions")
    print(f"Updated {migrated_refresh_tokens} refresh tokens")
