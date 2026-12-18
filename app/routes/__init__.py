from app.routes.auth_routes import (
    auth_bp
)

from app.routes.admin_routes import (
    admin_bp
)

from app.routes.voter_routes import (
    voter_bp
)

from app.routes.page_routes import (
    page_bp
)

from app.routes.password_routes import (
    password_bp
)

from app.routes.super_admin_routes import (
    super_admin_bp
)

from app.routes.candidate_routes import (
    candidate_bp
)


__all__ = [

    "auth_bp",

    "admin_bp",

    "voter_bp",

    "page_bp",

    "password_bp",

    "super_admin_bp",

    "candidate_bp"
]
