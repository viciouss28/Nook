
from pathlib import Path

from alembic import command
from alembic.config import Config


MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def upgrade_database() -> None:
    """Apply all pending database migrations."""

    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))

    command.upgrade(config, "head")
