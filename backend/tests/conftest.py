import sys
from pathlib import Path


def pytest_configure():
    backend_dir = Path(__file__).resolve().parents[1]
    app_dir = backend_dir / "app"

    # The codebase uses mixed import styles (e.g. `app.*` and bare `schemas/services`).
    # Adding both paths makes imports deterministic in tests without altering runtime code.
    sys.path.insert(0, str(backend_dir))
    sys.path.insert(0, str(app_dir))
