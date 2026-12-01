"""Shared Pytest fixtures for Milestone 1 tests."""

from collections.abc import Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings
from app.database.session import build_engine, get_db
from app.main import create_app


@pytest.fixture()
def test_db_url(tmp_path: Path) -> str:
    """Return an isolated temporary SQLite database URL for each test."""
    db_file = tmp_path / "cloudsentinel_test.db"
    return f"sqlite:///{db_file}"


@pytest.fixture()
def migrated_session(
    test_db_url: str, monkeypatch: pytest.MonkeyPatch
) -> Generator[Session, None, None]:
    """Run Alembic migrations on a temporary database and yield a Session."""
    monkeypatch.setenv("DATABASE_URL", test_db_url)
    get_settings.cache_clear()

    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", test_db_url)
    command.upgrade(alembic_cfg, "head")

    engine = build_engine(test_db_url)
    TestingSessionLocal = sessionmaker(
        bind=engine, autocommit=False, autoflush=False, expire_on_commit=False
    )
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()
        get_settings.cache_clear()


@pytest.fixture()
def client(
    migrated_session: Session, test_db_url: str
) -> Generator[TestClient, None, None]:
    """Return a FastAPI TestClient wired to the migrated test database."""
    app = create_app()
    test_settings = Settings(APP_ENV="test", DATABASE_URL=test_db_url)

    def _override_get_db() -> Generator[Session, None, None]:
        yield migrated_session

    app.dependency_overrides[get_db] = _override_get_db
    app.dependency_overrides[get_settings] = lambda: test_settings

    with TestClient(app) as test_client:
        yield test_client
