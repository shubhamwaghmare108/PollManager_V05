from flask import Flask

from app.config import Config

from app.extensions import (
    db,
    jwt,
    mail
)

from app.errors.handlers import (
    register_error_handlers
)


# =====================================
# Create Flask App
# =====================================

def create_app(test_config=None):

    app = Flask(__name__)

    app.config.from_object(Config)

    if test_config:

        app.config.update(
            test_config
        )


    # =================================
    # Initialize Extensions
    # =================================

    db.init_app(app)

    jwt.init_app(app)

    if mail:

        mail.init_app(app)


    # =================================
    # Register Error Handlers
    # =================================

    register_error_handlers(app)


    # =================================
    # Register Blueprints
    # =================================

    from app.routes import (
        auth_bp
    )
    from app.routes import (
        admin_bp
    )
    from app.routes import (
        voter_bp
    )
    from app.routes import (
        page_bp
    )
    from app.routes import (
        password_bp
    )
    from app.routes import (
        super_admin_bp
    )
    from app.routes import (
        candidate_bp
    )


    app.register_blueprint(
        page_bp
    )

    app.register_blueprint(
        auth_bp
    )

    app.register_blueprint(
        admin_bp
    )

    app.register_blueprint(
        voter_bp
    )

    app.register_blueprint(
        password_bp
    )

    app.register_blueprint(
        super_admin_bp
    )

    app.register_blueprint(
        candidate_bp
    )


    return app
