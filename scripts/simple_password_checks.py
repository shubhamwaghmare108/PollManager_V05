import sys
import os
sys.path.insert(0, 'd:\\PollManager_V03')
os.chdir('d:\\PollManager_V03')

# Test 1: Password generator
from app.utils.helpers import generate_random_password
pwd = generate_random_password()
print(f"Generated password: {pwd}, Length: {len(pwd)}")

# Test 2: Voter model
from app.models.voter import Voter
print(f"Voter model has password_change_required: {hasattr(Voter, 'password_change_required')}")

# Test 3: Check imports
from app.services.voter_service import VoterService
print(f"VoterService has force_change_password: {hasattr(VoterService, 'force_change_password')}")

print("All imports and basic checks passed!")
