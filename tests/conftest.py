import os
import sys
from pathlib import Path

import pytest

APP = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(APP))

# The tests empty the database, so they only run against one meant for that
url = os.environ.get("TEST_DATABASE_URL", "")
if not url.split("?")[0].endswith("_test"):
    pytest.exit("Set TEST_DATABASE_URL to a database whose name ends in _test", returncode=2)
os.environ["DATABASE_URL"] = url
os.environ["ADMIN_API_KEY"] = "test-key"

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from db import engine  # noqa: E402
from main import app  # noqa: E402


@pytest.fixture(scope="session")
def alembic_config():
    return Config(str(APP / "alembic.ini"))


@pytest.fixture(autouse=True)
def database(alembic_config):
    with engine.begin() as connection:
        connection.execute(text("DROP TABLE IF EXISTS users, foods, alembic_version"))
    command.upgrade(alembic_config, "head")


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def admin():
    return {"X-Admin-Key": "test-key"}
