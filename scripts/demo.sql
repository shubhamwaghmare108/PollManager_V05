-- ============================================
-- FIRST: Fix table constraints
-- ============================================
use pollmanager5;
-- Allow NULL password_hash for voters (they'll use setup links)
ALTER TABLE voters MODIFY COLUMN password_hash VARCHAR(255) NULL;

-- Add default value for is_deleted in polls
ALTER TABLE polls MODIFY COLUMN is_deleted BOOLEAN NOT NULL DEFAULT 0;

-- ============================================
-- 1. CREATE DEFAULT ORGANIZATION
-- ============================================

INSERT INTO organizations (
    organization_id,
    name, 
    slug, 
    email, 
    phone,
    address,
    is_active, 
    subscription_plan, 
    max_voters, 
    max_polls,
    created_at, 
    updated_at
) VALUES (
    1,
    'Demo Organization',
    'demo-org',
    'admin@pollmanager.com',
    '+1-555-123-4567',
    '123 Main Street, New York, NY 10001',
    1,
    'FREE',
    10000,
    100,
    NOW(),
    NOW()
);

-- ============================================
-- 2. CREATE SUPER ADMIN USER
-- ============================================

INSERT INTO users (
    user_id,
    username,
    email,
    full_name,
    password_hash,
    role,
    is_super_admin,
    is_verified,
    is_active,
    password_change_required,
    organization_id,
    created_at,
    updated_at
) VALUES (
    1,
    'superadmin',
    'superadmin@pollmanager.com',
    'Super Administrator',
    'pbkdf2:sha256:600000$V7tqXVq5Z1WpL3Uu$7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b',
    'ADMIN',
    1,
    1,
    1,
    1,
    1,
    NOW(),
    NOW()
);

INSERT INTO admins (
    admin_id,
    user_id,
    organization_id,
    username,
    email,
    password_hash,
    is_active,
    is_super_admin,
    created_at,
    updated_at
) VALUES (
    1,
    1,
    1,
    'superadmin',
    'superadmin@pollmanager.com',
    'pbkdf2:sha256:600000$V7tqXVq5Z1WpL3Uu$7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b',
    1,
    1,
    NOW(),
    NOW()
);

-- ============================================
-- 3. CREATE REGULAR ADMIN USER
-- ============================================

INSERT INTO users (
    user_id,
    username,
    email,
    full_name,
    password_hash,
    role,
    is_super_admin,
    is_verified,
    is_active,
    password_change_required,
    organization_id,
    created_at,
    updated_at
) VALUES (
    2,
    'admin',
    'admin@pollmanager.com',
    'Organization Admin',
    'pbkdf2:sha256:600000$V7tqXVq5Z1WpL3Uu$7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b',
    'ADMIN',
    0,
    1,
    1,
    1,
    1,
    NOW(),
    NOW()
);

INSERT INTO admins (
    admin_id,
    user_id,
    organization_id,
    username,
    email,
    password_hash,
    is_active,
    is_super_admin,
    created_at,
    updated_at
) VALUES (
    2,
    2,
    1,
    'admin',
    'admin@pollmanager.com',
    'pbkdf2:sha256:600000$V7tqXVq5Z1WpL3Uu$7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b',
    1,
    0,
    NOW(),
    NOW()
);

-- ============================================
-- 4. CREATE SAMPLE VOTERS (NULL password_hash)
-- ============================================

INSERT INTO voters (
    voter_id,
    user_id,
    organization_id,
    name,
    email,
    password_hash,
    is_active,
    is_verified,
    password_change_required,
    created_at,
    updated_at
) VALUES 
(1, NULL, 1, 'John Doe', 'john.doe@example.com', NULL, 1, 0, 1, NOW(), NOW()),
(2, NULL, 1, 'Jane Smith', 'jane.smith@example.com', NULL, 1, 0, 1, NOW(), NOW()),
(3, NULL, 1, 'Bob Johnson', 'bob.johnson@example.com', NULL, 1, 0, 1, NOW(), NOW());

-- ============================================
-- 5. CREATE SAMPLE POLL
-- ============================================

INSERT INTO polls (
    poll_id,
    organization_id,
    title,
    description,
    status,
    result_declared,
    created_by,
    is_deleted,
    deleted_at,
    created_at,
    updated_at
) VALUES (
    1,
    1,
    'Demo Presidential Election 2024',
    'This is a sample poll to demonstrate the voting system. Vote for your favorite candidate!',
    'CREATED',
    0,
    1,
    0,
    NULL,
    NOW(),
    NOW()
);

-- ============================================
-- 6. CREATE SAMPLE PARTIES
-- ============================================

INSERT INTO parties (
    party_id,
    poll_id,
    party_name,
    short_name,
    description,
    is_active,
    created_at,
    updated_at
) VALUES 
(1, 1, 'Bharatiya Janata Party', 'BJP', 'National Democratic Alliance party', 1, NOW(), NOW()),
(2, 1, 'Indian National Congress', 'INC', 'United Progressive Alliance party', 1, NOW(), NOW()),
(3, 1, 'Aam Aadmi Party', 'AAP', 'Anti-corruption party', 1, NOW(), NOW());

-- ============================================
-- 7. CREATE SAMPLE CANDIDATES
-- ============================================

INSERT INTO candidates (
    candidate_id,
    poll_id,
    party_id,
    candidate_name,
    manifesto,
    is_approved,
    approved_by,
    approved_at,
    created_at,
    updated_at
) VALUES 
(1, 1, 1, 'Narendra Modi', 'Development, National Security, Digital India', 1, 1, NOW(), NOW(), NOW()),
(2, 1, 2, 'Rahul Gandhi', 'Youth Empowerment, Economic Equality, Social Justice', 1, 1, NOW(), NOW(), NOW()),
(3, 1, 3, 'Arvind Kejriwal', 'Education, Healthcare, Anti-Corruption', 1, 1, NOW(), NOW(), NOW());

-- ============================================
-- 8. ASSIGN VOTERS TO POLL
-- ============================================

INSERT INTO poll_voters (
    poll_id,
    voter_id,
    added_by,
    has_voted,
    invitation_sent,
    access_revoked,
    created_at
) VALUES 
(1, 1, 1, 0, 0, 0, NOW()),
(1, 2, 1, 0, 0, 0, NOW()),
(1, 3, 1, 0, 0, 0, NOW());

-- ============================================
-- 9. CREATE DEFAULT SUBSCRIPTION
-- ============================================

INSERT INTO subscriptions (
    subscription_id,
    organization_id,
    plan_name,
    billing_cycle,
    amount,
    currency,
    max_admins,
    max_voters,
    max_polls,
    max_storage_mb,
    status,
    starts_at,
    expires_at,
    auto_renew,
    created_at,
    updated_at
) VALUES (
    1,
    1,
    'FREE',
    'MONTHLY',
    0.00,
    'USD',
    5,
    1000,
    50,
    100,
    'ACTIVE',
    NOW(),
    DATE_ADD(NOW(), INTERVAL 12 MONTH),
    0,
    NOW(),
    NOW()
);

-- ============================================
-- 10. FIX EXISTING DATA
-- ============================================

UPDATE polls SET organization_id = 1 WHERE organization_id = 0 OR organization_id IS NULL;
UPDATE admins SET organization_id = 1 WHERE organization_id = 0 OR organization_id IS NULL;
UPDATE users SET organization_id = 1 WHERE organization_id = 0 OR organization_id IS NULL;

-- ============================================
-- VERIFICATION
-- ============================================

SELECT '=== ORGANIZATIONS ===' as '';
SELECT organization_id, name, email FROM organizations;

SELECT '=== ADMINS ===' as '';
SELECT admin_id, username, is_super_admin FROM admins;

SELECT '=== VOTERS ===' as '';
SELECT voter_id, name, email FROM voters;

SELECT '=== POLLS ===' as '';
SELECT poll_id, title, status, organization_id FROM polls;

SELECT '=== POLL VOTERS ===' as '';
SELECT pv.poll_id, pv.voter_id, v.name 
FROM poll_voters pv
JOIN voters v ON pv.voter_id = v.voter_id;

SELECT '=== SUMMARY ===' as '';
SELECT 'Total Organizations' as Metric, COUNT(*) as Value FROM organizations
UNION ALL
SELECT 'Total Admins', COUNT(*) FROM admins
UNION ALL
SELECT 'Total Voters', COUNT(*) FROM voters
UNION ALL
SELECT 'Total Polls', COUNT(*) FROM polls
UNION ALL
SELECT 'Total Parties', COUNT(*) FROM parties
UNION ALL
SELECT 'Total Candidates', COUNT(*) FROM candidates
UNION ALL
SELECT 'Total Poll Voters', COUNT(*) FROM poll_voters;

SELECT '=== SEED COMPLETED SUCCESSFULLY ===' as '';