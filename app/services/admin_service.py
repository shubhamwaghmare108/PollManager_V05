import csv
import io
import secrets

from sqlalchemy import func

from flask_jwt_extended import (
    decode_token,
    get_jwt_identity
)

from werkzeug.security import (
    generate_password_hash
)

from app.extensions import db
from app.utils.tenant import (
    current_organization,
    get_tenant_object_or_404
)

from app.models.poll import Poll
from app.models.admin import Admin
from app.models.party import Party
from app.models.candidate import Candidate
from app.models.voter import Voter
from app.models.poll_voter import PollVoter
from app.models.vote import Vote
from app.models.constants import MIN_PASSWORD_LENGTH

from app.errors.exceptions import (
    ValidationError,
    NotFoundError,
    AuthorizationError
)

from app.validators.validators import (
    validate_required,
    validate_email,
    validate_csv_file
)

from app.utils.logger import logger

from app.services.mail_service import MailService


class AdminService:

    @staticmethod
    def setup_password(token, password):
        """Setup admin password using token."""
        
        if not token or not password:
            raise ValidationError("Token and password are required.")
        
        if len(password) < MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
        
        try:
            token_data = decode_token(token)
        except Exception:
            raise ValidationError("Invalid or expired token.")
        
        admin_id = token_data.get("admin_id") or token_data.get("sub")
        if not admin_id:
            raise ValidationError("Invalid token payload.")
        
        admin = db.session.get(Admin, admin_id)
        if not admin:
            raise NotFoundError("Admin not found.")
        
        if admin.password_hash:
            raise ValidationError("Password already setup.")
        
        try:
            admin.password_hash = generate_password_hash(password)
            db.session.commit()
            return {"message": "Password setup successful."}
        except Exception as error:
            db.session.rollback()
            logger.error(f"Password setup failed: {error}")
            raise ValidationError("Failed to setup password.")

    @staticmethod
    def create_poll(data):
        title = data.get("title", "").strip()
        description = data.get("description", "").strip()
        
        validate_required(title, "Poll title")
        
        admin_id = get_jwt_identity()
        organization_id = current_organization()
        
        # Verify admin belongs to this organization
        admin = Admin.query.filter_by(
            admin_id=admin_id,
            organization_id=organization_id
        ).first()
        
        if not admin:
            raise AuthorizationError("You don't have permission to create polls for this organization")
        
        poll = Poll(
            title=title,
            description=description,
            created_by=admin_id,
            organization_id=organization_id
        )
        
        db.session.add(poll)
        db.session.commit()
        
        logger.info(f"Poll created: {title}")
        return poll.to_dict()

    @staticmethod
    def add_party(poll_id, data):
        party_name = data.get("party_name", "").strip()
        validate_required(party_name, "Party name")
        
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        if poll.result_declared:
            raise ValidationError("Cannot add party after result is declared")
        
        existing_party = Party.query.filter_by(
            poll_id=poll_id,
            party_name=party_name
        ).first()
        
        if existing_party:
            raise ValidationError("Party already exists")
        
        party = Party(poll_id=poll_id, party_name=party_name)
        db.session.add(party)
        db.session.commit()
        
        logger.info(f"Party added: {party_name}")
        return party.to_dict()

    @staticmethod
    def add_candidate(poll_id, data):
        candidate_name = data.get("candidate_name", "").strip()
        party_id = data.get("party_id")
        manifesto = data.get("manifesto", "").strip()
        
        validate_required(candidate_name, "Candidate name")
        validate_required(party_id, "Party ID")
        
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        if poll.result_declared:
            raise ValidationError("Cannot add candidate after result is declared")
        
        party = Party.query.filter_by(party_id=party_id, poll_id=poll_id).first()
        if not party:
            raise ValidationError("Invalid party")
        
        existing_candidate = Candidate.query.filter_by(
            poll_id=poll_id,
            candidate_name=candidate_name
        ).first()
        
        if existing_candidate:
            raise ValidationError("Candidate already exists")
        
        candidate = Candidate(
            poll_id=poll_id,
            party_id=party_id,
            candidate_name=candidate_name,
            manifesto=manifesto
        )
        
        db.session.add(candidate)
        db.session.commit()
        
        logger.info(f"Candidate added: {candidate_name}")
        return candidate.to_dict()

    @staticmethod
    def upload_voters_csv(poll_id, file):
        """Upload voters from CSV - sends password setup links (no passwords in email)"""
        
        if not file:
            raise ValidationError("No file provided")
        
        validate_csv_file(file.filename)
        
        # File size validation (5MB max)
        MAX_FILE_SIZE = 5 * 1024 * 1024
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        if file_size > MAX_FILE_SIZE:
            raise ValidationError(f"File too large. Maximum size is 5MB. Your file is {file_size / 1024 / 1024:.2f}MB.")
        
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        if poll.result_declared:
            raise ValidationError("Cannot upload voters after result is declared")
        
        # Read CSV
        stream = io.StringIO(file.stream.read().decode("utf-8"))
        reader = csv.DictReader(stream)
        
        csv_rows = []
        skipped = 0
        
        for row in reader:
            try:
                name = row.get("name", "").strip()
                email = row.get("email", "").strip().lower()
                
                validate_required(name, "Name")
                validate_required(email, "Email")
                validate_email(email)
                
                csv_rows.append({"name": name, "email": email})
                
            except Exception as e:
                skipped += 1
                logger.warning(f"CSV row skipped: {str(e)}")
        
        if not csv_rows:
            return {
                "inserted": 0,
                "skipped": skipped,
                "email_sent": 0,
                "email_failed": 0,
                "email_queued": 0
            }
        
        # Remove duplicate emails
        unique_rows = {}
        for row in csv_rows:
            if row["email"] not in unique_rows:
                unique_rows[row["email"]] = row
        csv_rows = list(unique_rows.values())
        
        emails = [row["email"] for row in csv_rows]
        
        # Fetch existing voters
        existing_voters = Voter.query.filter(Voter.email.in_(emails)).all()
        existing_voter_map = {voter.email: voter for voter in existing_voters}
        existing_voter_ids = [voter.voter_id for voter in existing_voters]
        
        # Check existing poll voters
        existing_poll_voters = PollVoter.query.with_entities(
            PollVoter.voter_id
        ).filter(
            PollVoter.poll_id == poll_id,
            PollVoter.voter_id.in_(existing_voter_ids)
        ).all()
        existing_poll_voter_set = {voter_id for (voter_id,) in existing_poll_voters}
        
        inserted = 0
        new_voters_data = []
        poll_voters_data = []
        mail_queue = []
        
        # Process rows
        for row in csv_rows:
            try:
                name = row["name"]
                email = row["email"]
                voter = existing_voter_map.get(email)
                
                if voter:
                    if voter.voter_id in existing_poll_voter_set:
                        skipped += 1
                        continue

                    # Set a temporary random password hash so DB constraints
                    # are satisfied and the user cannot login until they
                    # complete password setup.
                    temp_pw = secrets.token_urlsafe(32)
                    voter.password_change_required = True
                    voter.password_hash = generate_password_hash(temp_pw)

                    poll_voters_data.append({
                        "poll_id": poll_id,
                        "voter_id": voter.voter_id
                    })

                    mail_queue.append({"voter": voter})
                    inserted += 1
                    
                else:
                    # For new voters, create a temporary random password hash
                    # so the row satisfies NOT NULL and the voter must set
                    # their password via the emailed setup flow.
                    temp_pw = secrets.token_urlsafe(32)
                    new_voters_data.append({
                        "name": name,
                        "email": email,
                        "password_hash": generate_password_hash(temp_pw),
                        "password_change_required": True
                    })
                    inserted += 1
                    
            except Exception as e:
                skipped += 1
                logger.warning(f"Error processing row: {str(e)}")
        
        # Bulk operations
        try:
            if new_voters_data:
                db.session.bulk_insert_mappings(Voter, new_voters_data)
                db.session.commit()
                
                new_emails = [row["email"] for row in new_voters_data]
                if new_emails:
                    new_voters = Voter.query.filter(Voter.email.in_(new_emails)).all()
                    for voter in new_voters:
                        poll_voters_data.append({
                            "poll_id": poll_id,
                            "voter_id": voter.voter_id
                        })
                        mail_queue.append({"voter": voter})
            
            if poll_voters_data:
                db.session.bulk_insert_mappings(PollVoter, poll_voters_data)
            
            db.session.commit()
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"CSV upload failed: {str(e)}")
            raise ValidationError("Failed to upload voters")
        
        # Send password setup emails
        mail_enabled = MailService.is_mail_enabled()
        email_sent = 0
        email_failed = 0
        
        if mail_enabled and mail_queue:
            serialized_mail_queue = []
            for item in mail_queue:
                voter = item.get("voter")
                serialized_mail_queue.append({
                    "voter": {
                        "voter_id": voter.voter_id,
                        "name": voter.name,
                        "email": voter.email
                    }
                })
            
            MailService.send_bulk_voter_password_setup_mails_async(
                serialized_mail_queue,
                {
                    "title": poll.title,
                    "description": poll.description
                }
            )
            
            email_queued = len(mail_queue)
        else:
            email_queued = 0
            email_failed = len(mail_queue) if not mail_enabled else 0
        
        logger.info(f"Voters uploaded to poll {poll_id}. Inserted: {inserted}, Skipped: {skipped}, Emails queued: {email_queued}")
        
        return {
            "inserted": inserted,
            "skipped": skipped,
            "email_sent": email_sent,
            "email_failed": email_failed,
            "email_queued": email_queued
        }

    @staticmethod
    def start_poll(poll_id):
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        if poll.status != "CREATED":
            raise ValidationError("Poll cannot be started")
        
        candidate_exists = Candidate.query.filter_by(poll_id=poll_id).first()
        if not candidate_exists:
            raise ValidationError("Add candidates first")
        
        poll.status = "ACTIVE"
        db.session.commit()
        
        logger.info(f"Poll started: {poll_id}")
        return {"message": "Poll started"}

    @staticmethod
    def stop_poll(poll_id):
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        if poll.status != "ACTIVE":
            raise ValidationError("Poll is not active")
        
        poll.status = "CLOSED"
        db.session.commit()
        
        logger.info(f"Poll stopped: {poll_id}")
        return {"message": "Poll stopped"}

    @staticmethod
    def declare_result(poll_id):
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        if poll.status != "CLOSED":
            raise ValidationError("Poll must be closed")
        
        if poll.result_declared:
            raise ValidationError("Result already declared")
        
        poll.result_declared = True
        db.session.commit()
        
        logger.info(f"Result declared for poll {poll_id}")
        return {"message": "Result declared"}

    @staticmethod
    def get_poll_result(poll_id):
        poll = get_tenant_object_or_404(Poll, poll_id)
        
        candidates = Candidate.query.filter_by(poll_id=poll_id).all()
        total_eligible = PollVoter.query.filter_by(poll_id=poll_id).count()
        total_votes = Vote.query.filter_by(poll_id=poll_id).count()
        
        vote_results = (
            db.session.query(
                Vote.candidate_id,
                func.count(Vote.vote_id)
            )
            .filter(Vote.poll_id == poll_id)
            .group_by(Vote.candidate_id)
            .all()
        )
        
        vote_map = {candidate_id: vote_count for candidate_id, vote_count in vote_results}
        
        candidate_results = []
        for candidate in candidates:
            vote_count = vote_map.get(candidate.candidate_id, 0)
            vote_percentage = round((vote_count / total_votes) * 100, 2) if total_votes else 0
            
            candidate_results.append({
                "candidate_id": candidate.candidate_id,
                "candidate_name": candidate.candidate_name,
                "party_name": candidate.party.party_name if candidate.party else None,
                "manifesto": candidate.manifesto,
                "votes": vote_count,
                "vote_percentage": vote_percentage
            })
        
        candidate_results.sort(key=lambda item: item["votes"], reverse=True)
        
        for index, item in enumerate(candidate_results, start=1):
            item["rank"] = index
        
        winner = candidate_results[0] if candidate_results and total_votes > 0 else None
        
        is_tie = False
        if winner and len(candidate_results) > 1:
            is_tie = candidate_results[1]["votes"] == winner["votes"]
        
        turnout_percentage = round((total_votes / total_eligible) * 100, 2) if total_eligible else 0
        
        return {
            "poll": poll.to_dict(),
            "summary": {
                "total_candidates": len(candidate_results),
                "total_eligible_voters": total_eligible,
                "total_votes": total_votes,
                "turnout_percentage": turnout_percentage,
                "is_tie": is_tie
            },
            "winner": winner,
            "candidates": candidate_results
        }