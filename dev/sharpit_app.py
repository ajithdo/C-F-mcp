"""Dev-only entry point: supra-daemon with the sharpit developer console.

Not part of the wheel (hatch packages only ``src/supra``) and never imported by
shipped code. sharpit is a dev-only dependency. Run::

    uv run --with "sharpit==0.4.0" uvicorn dev.sharpit_app:app --reload
"""

import sharpit

# Patch sqlite3.connect before the app is imported, so import-time connections are traced.
sharpit.attach_sql_sources()

from supra.ui.app import app  # noqa: E402 - must come after the patch

sharpit.install(app)

__all__ = ["app"]
