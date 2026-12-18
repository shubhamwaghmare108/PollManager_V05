from enum import Enum


# =====================================
# Poll Status Enum
# =====================================

class PollStatus(Enum):

    CREATED = "CREATED"

    ACTIVE = "ACTIVE"

    CLOSED = "CLOSED"

    RESULT_DECLARED = "RESULT_DECLARED"


# =====================================
# Notification Type Enum
# =====================================

class NotificationType(Enum):

    GENERAL = "GENERAL"

    POLL_CREATED = "POLL_CREATED"

    POLL_STARTED = "POLL_STARTED"

    POLL_ENDED = "POLL_ENDED"

    RESULT_DECLARED = "RESULT_DECLARED"

    CANDIDATE_APPROVED = (
        "CANDIDATE_APPROVED"
    )

    PASSWORD_RESET = (
        "PASSWORD_RESET"
    )


# =====================================
# Notification Priority Enum
# =====================================

class NotificationPriority(Enum):

    LOW = "LOW"

    NORMAL = "NORMAL"

    HIGH = "HIGH"

    CRITICAL = "CRITICAL"


# =====================================
# Email Status Enum
# =====================================

class EmailStatus(Enum):

    PENDING = "PENDING"

    RETRYING = "RETRYING"

    SENT = "SENT"

    FAILED = "FAILED"


# =====================================
# Email Type Enum
# =====================================

class EmailType(Enum):

    OTP = "OTP"

    WELCOME = "WELCOME"

    PASSWORD_RESET = (
        "PASSWORD_RESET"
    )

    POLL_INVITATION = (
        "POLL_INVITATION"
    )

    RESULT_DECLARED = (
        "RESULT_DECLARED"
    )


# =====================================
# OTP Purpose Enum
# =====================================

class OTPPurpose(Enum):

    EMAIL_VERIFICATION = (
        "EMAIL_VERIFICATION"
    )

    PASSWORD_RESET = (
        "PASSWORD_RESET"
    )

    LOGIN_VERIFICATION = (
        "LOGIN_VERIFICATION"
    )


# =====================================
# Audit Severity Enum
# =====================================

class AuditSeverity(Enum):

    INFO = "INFO"

    WARNING = "WARNING"

    ERROR = "ERROR"

    CRITICAL = "CRITICAL"


# =====================================
# Audit Status Enum
# =====================================

class AuditStatus(Enum):

    SUCCESS = "SUCCESS"

    FAILED = "FAILED"


# =====================================
# File Visibility Enum
# =====================================

class FileVisibility(Enum):

    PUBLIC = "PUBLIC"

    PRIVATE = "PRIVATE"


# =====================================
# File Category Enum
# =====================================

class FileCategory(Enum):

    GENERAL = "GENERAL"

    PARTY_LOGO = "PARTY_LOGO"

    CANDIDATE_PHOTO = (
        "CANDIDATE_PHOTO"
    )

    DOCUMENT = "DOCUMENT"


# =====================================
# Subscription Plan Enum
# =====================================

class SubscriptionPlan(Enum):

    FREE = "FREE"

    BASIC = "BASIC"

    PREMIUM = "PREMIUM"

    ENTERPRISE = "ENTERPRISE"