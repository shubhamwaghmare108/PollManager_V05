# =====================================
# Roles
# =====================================

SUPER_ADMIN = "SUPER_ADMIN"

ADMIN = "ADMIN"

CANDIDATE = "CANDIDATE"

VOTER = "VOTER"


# =====================================
# Role Hierarchy
# =====================================

ROLE_HIERARCHY = {

    SUPER_ADMIN: 4,

    ADMIN: 3,

    CANDIDATE: 2,

    VOTER: 1
}


# =====================================
# JWT Token Types
# =====================================

ACCESS_TOKEN = "ACCESS"

REFRESH_TOKEN = "REFRESH"


# =====================================
# OTP Expiry
# =====================================

OTP_EXPIRY_MINUTES = 10


# =====================================
# Refresh Token Expiry
# =====================================

REFRESH_TOKEN_DAYS = 30


# =====================================
# Password Rules
# =====================================

MIN_PASSWORD_LENGTH = 8

MAX_PASSWORD_LENGTH = 128


# =====================================
# Pagination Defaults
# =====================================

DEFAULT_PAGE = 1

DEFAULT_PER_PAGE = 10

MAX_PER_PAGE = 100


# =====================================
# File Upload Limits
# =====================================

MAX_FILE_SIZE = (
    5 * 1024 * 1024
)

ALLOWED_IMAGE_EXTENSIONS = {

    "png",

    "jpg",

    "jpeg",

    "webp"
}

ALLOWED_DOCUMENT_EXTENSIONS = {

    "pdf",

    "doc",

    "docx"
}


# =====================================
# Notification Priorities
# =====================================

LOW_PRIORITY = "LOW"

NORMAL_PRIORITY = "NORMAL"

HIGH_PRIORITY = "HIGH"

CRITICAL_PRIORITY = "CRITICAL"


# =====================================
# Audit Actions
# =====================================

AUDIT_LOGIN = "LOGIN"

AUDIT_LOGOUT = "LOGOUT"

AUDIT_REFRESH = "REFRESH"

AUDIT_CREATE = "CREATE"

AUDIT_UPDATE = "UPDATE"

AUDIT_DELETE = "DELETE"

AUDIT_VOTE = "VOTE"

AUDIT_RESULT_DECLARE = (
    "RESULT_DECLARE"
)


# =====================================
# Email Retry Configuration
# =====================================

MAX_EMAIL_RETRIES = 3

EMAIL_RETRY_DELAY_MINUTES = 5


# =====================================
# Poll Settings
# =====================================

MAX_CANDIDATES_PER_POLL = 50

MAX_VOTERS_PER_POLL = 10000