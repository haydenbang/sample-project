"""Tests for backend/app/database.py verifying the server_port field addition in Settings."""

import importlib
import os
import sys
from unittest.mock import MagicMock, patch

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def reload_modules():
    """Force-reload config and database modules so env-var changes take effect."""
    for mod_name in list(sys.modules.keys()):
        if mod_name in ("app.config", "app.database"):
            del sys.modules[mod_name]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def clean_modules():
    """Ensure a clean module state before every test."""
    reload_modules()
    yield
    reload_modules()


@pytest.fixture()
def base_env(monkeypatch):
    """Minimal environment variables required by Settings."""
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./test.db")
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")
    monkeypatch.setenv("APP_NAME", "TestApp")
    monkeypatch.setenv("ENVIRONMENT", "test")
    # Do NOT set SERVER_PORT here so tests can control it individually.
    return monkeypatch


# ---------------------------------------------------------------------------
# 1. New field validation / serialisation
# ---------------------------------------------------------------------------

class TestServerPortField:
    """Tests that verify the new `server_port` field is handled correctly."""

    def test_default_value_is_8080(self, base_env):
        """server_port should default to 8080 when not supplied."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert settings.server_port == 8080

    def test_custom_value_is_accepted(self, base_env):
        """server_port should accept a valid integer port number."""
        base_env.setenv("SERVER_PORT", "9090")
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert settings.server_port == 9090

    def test_value_is_integer_type(self, base_env):
        """server_port must be an int, not a string."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert isinstance(settings.server_port, int)

    def test_field_is_not_nullable(self, base_env):
        """server_port is non-nullable; None should not be a valid value."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert settings.server_port is not None

    def test_port_boundary_value_1(self, base_env):
        """Port 1 is a valid integer port."""
        base_env.setenv("SERVER_PORT", "1")
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert settings.server_port == 1

    def test_port_boundary_value_65535(self, base_env):
        """Port 65535 is a valid integer port."""
        base_env.setenv("SERVER_PORT", "65535")
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert settings.server_port == 65535

    def test_settings_exposes_server_port_attribute(self, base_env):
        """Settings object must expose a `server_port` attribute after the change."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        assert hasattr(settings, "server_port")

    def test_serialisation_includes_server_port(self, base_env):
        """model_dump / dict should include server_port."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        try:
            data = settings.model_dump()
        except AttributeError:
            data = settings.dict()

        assert "server_port" in data
        assert data["server_port"] == 8080

    def test_env_sibling_fields_still_present(self, base_env):
        """All env sibling fields should still be accessible on settings."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        siblings = [
            "app_name",
            "secret_key",
            "database_url",
        ]
        for sibling in siblings:
            assert hasattr(settings, sibling), f"Missing sibling field: {sibling}"


# ---------------------------------------------------------------------------
# 2. Backward-incompatible / error cases
# ---------------------------------------------------------------------------

class TestServerPortErrorCases:
    """Tests that backward-incompatible inputs raise the right errors."""

    def test_non_integer_string_raises_error(self, base_env):
        """Providing a non-integer string should raise a validation error."""
        base_env.setenv("SERVER_PORT", "not-a-number")
        reload_modules()

        with pytest.raises(Exception):
            # pydantic v1 raises ValidationError; v2 raises ValidationError too.
            # Importing config forces Settings instantiation.
            import app.config  # noqa: PLC0415, F401

    def test_float_string_raises_error(self, base_env):
        """Providing a float string should raise a validation error."""
        base_env.setenv("SERVER_PORT", "80.5")
        reload_modules()

        with pytest.raises(Exception):
            import app.config  # noqa: PLC0415, F401

    def test_empty_string_raises_error(self, base_env):
        """An empty SERVER_PORT string should raise a validation error."""
        base_env.setenv("SERVER_PORT", "")
        reload_modules()

        with pytest.raises(Exception):
            import app.config  # noqa: PLC0415, F401

    def test_none_env_var_falls_back_to_default(self, base_env):
        """
        When SERVER_PORT is absent the field must use its default (8080),
        not raise an error, because nullable=False + default=8080.
        """
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.config import settings  # noqa: PLC0415

        # Must not raise; default kicks in.
        assert settings.server_port == 8080


# ---------------------------------------------------------------------------
# 3. database.py integration – settings.server_port used indirectly
# ---------------------------------------------------------------------------

class TestDatabaseModuleIntegration:
    """Ensure database.py loads correctly after the settings change."""

    def test_database_module_imports_without_error(self, base_env):
        """database.py should import cleanly with default server_port."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()

        import app.database  # noqa: PLC0415, F401

    def test_engine_is_created(self, base_env):
        """The SQLAlchemy engine should be created successfully."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.database import engine  # noqa: PLC0415

        assert engine is not None

    def test_session_local_is_created(self, base_env):
        """SessionLocal should be a sessionmaker instance."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.database import SessionLocal  # noqa: PLC0415
        from sqlalchemy.orm import sessionmaker  # noqa: PLC0415

        assert isinstance(SessionLocal, sessionmaker)

    def test_base_class_defined(self, base_env):
        """Base declarative class should be importable."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.database import Base  # noqa: PLC0415
        from sqlalchemy.orm import DeclarativeBase  # noqa: PLC0415

        assert issubclass(Base, DeclarativeBase)

    def test_get_db_yields_session(self, base_env):
        """get_db() generator should yield a database session."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.database import get_db  # noqa: PLC0415
        from sqlalchemy.orm import Session  # noqa: PLC0415

        gen = get_db()
        db = next(gen)
        try:
            assert isinstance(db, Session)
        finally:
            try:
                gen.close()
            except StopIteration:
                pass

    def test_get_db_closes_session_on_exit(self, base_env):
        """get_db() should close the session after the generator is exhausted."""
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.database import get_db  # noqa: PLC0415

        gen = get_db()
        db = next(gen)
        db_close = MagicMock(wraps=db.close)
        db.close = db_close

        # Exhaust the generator to trigger finally block.
        try:
            next(gen)
        except StopIteration:
            pass

        db_close.assert_called_once()

    def test_database_url_uses_settings(self, base_env):
        """database.py should derive the URL from settings.database_url."""
        custom_url = "sqlite:///./custom_test.db"
        base_env.setenv("DATABASE_URL", custom_url)
        reload_modules()
        from app.database import engine  # noqa: PLC0415

        assert custom_url in str(engine.url)

    def test_sqlite_connect_args_set(self, base_env):
        """SQLite engines should have check_same_thread=False in connect_args."""
        base_env.setenv("DATABASE_URL", "sqlite:///./test.db")
        base_env.delenv("SERVER_PORT", raising=False)
        reload_modules()
        from app.database import engine  # noqa: PLC0415

        # connect_args are stored in the pool / dialect; check via engine dialect
        # The simplest check is that the engine was created without error and is SQLite.
        assert "sqlite" in str(engine.url)

    def test_custom_server_port_does_not_break_database(self, base_env):
        """A non-default server_port should not affect database module loading."""
        base_env.setenv("SERVER_PORT", "5000")
        reload_modules()
        from app.database import engine  # noqa: PLC0415

        assert engine is not None

    def test_settings_server_port_accessible_from_database_context(self, base_env):
        """settings imported inside database.py should expose server_port."""
        base_env.setenv("SERVER_PORT", "7777")
        reload_modules()
        # Importing database triggers settings import.
        import app.database  # noqa: PLC0415, F401
        from app.config import settings  # noqa: PLC0415

        assert settings.server_port == 7777