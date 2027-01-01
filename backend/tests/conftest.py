"""Test configuration.

The application's secret-bearing settings have no defaults so production fails
fast when they are missing. Tests inject safe placeholders here, before any
application module imports the settings, so the suite can run without a local
``.env`` file. These values are never used to reach a real service.
"""

import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://unearth:unearth@localhost:5433/unearth")
os.environ.setdefault(
    "READ_ONLY_DATABASE_URL", "postgresql+psycopg://unearth_ro:unearth_ro@localhost:5433/legacy_demo"
)
os.environ.setdefault("UNEARTH_MASTER_KEY", "test-master-key-0123456789-abcdef")
os.environ.setdefault("JWT_SECRET", "test-jwt-secret-0123456789-abcdef")
