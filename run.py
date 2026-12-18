import os
import sys

# Ensure we import the local repo's `app/` package (avoids name collisions
# with other projects that also have a top-level `app` module).
sys.path.insert(
    0,
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

from app import create_app


# =====================================
# Create Flask Application
# =====================================

app = create_app()


# =====================================
# Run Server
# =====================================

if __name__ == "__main__":

    app.run(

        debug=True,

        host="0.0.0.0",

        port=5000
    )