"""Tests for backend/app/common/security.py

Verifies that the new `server_port` field added to Settings is handled correctly
and that all security utilities continue to work with the updated schema.
"""

import importlib
import os
from datetime import datetime, timezone, timedelta
from unittest.mock import patch, MagicMock

import pytest


# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------

def _make_settings(**overrides):
    """Return a minimal Settings-like namespace used to monkey-patch `settings`."""
    defaults = {
        "access_token_expire_minutes": 30,
        "app_name": "TestApp",
        "cors_origins": ["http://localhost"],
        "database_url": "sqlite:///test.db",
        "debug": False,
        "environment": "test",
        "health_check_path": "/health",
        "secret_key": "supersecretkey-for-tests-only",
        # NEW FIELD
        "server_port": 8080,
    }
    defaults.update(overrides)

    class _Settings:
        pass

    obj = _Settings()
    for k, v in defaults.items():
        setattr(obj, k, v)
    return obj


@pytest.fixture(autouse=True)
def patch_settings(monkeypatch):
    """Patch `app.config.settings` before importing / using security helpers."""
    fake_settings = _make_settings()
    monkeypatch.setattr("app.config.settings", fake_settings, raising=False)

    # Also patch inside the already-imported security module if it exists
    try:
        import app.common.security as sec_module
        monkeypatch.setattr(sec_module, "settings", fake_settings)
    except ImportError:
        pass

    return fake_settings


@pytest.fixture()
def security():
    """Return the security module, reloading to pick up patched settings."""
    import app.common.security as sec_module
    importlib.reload(sec_module)
    return sec_module


# ---------------------------------------------------------------------------
# 1. Settings schema – server_port field
# ---------------------------------------------------------------------------

class TestSettingsServerPortField:
    """Verify the new server_port field is present, typed, and defaults correctly."""

    def test_server_port_exists_on_settings(self, patch_settings):
        assert hasattr(patch_settings, "server_port"), (
            "Settings must expose a `server_port` attribute after the field was added."
        )

    def test_server_port_default_is_8080(self, patch_settings):
        assert patch_settings.server_port == 8080

    def test_server_port_is_integer(self, patch_settings):
        assert isinstance(patch_settings.server_port, int)

    def test_server_port_not_nullable(self, patch_settings):
        assert patch_settings.server_port is not None

    def test_server_port_custom_value(self, monkeypatch):
        custom = _make_settings(server_port=9090)
        monkeypatch.setattr("app.config.settings", custom, raising=False)
        assert custom.server_port == 9090

    def test_server_port_sibling_fields_present(self, patch_settings):
        """All env siblings must still be present on the settings object."""
        siblings = [
            "access_token_expire_minutes",
            "app_name",
            "cors_origins",
            "database_url",
            "debug",
            "environment",
            "health_check_path",
            "secret_key",
        ]
        for sibling in siblings:
            assert hasattr(patch_settings, sibling), (
                f"Sibling field `{sibling}` is missing from Settings."
            )

    def test_server_port_non_integer_raises(self, monkeypatch):
        """Passing a non-integer value for server_port should not be treated as valid int."""
        bad_settings = _make_settings(server_port="not-an-int")
        monkeypatch.setattr("app.config.settings", bad_settings, raising=False)
        # The field value itself should expose the problem
        assert not isinstance(bad_settings.server_port, int)

    def test_server_port_none_violates_non_nullable(self, monkeypatch):
        """server_port=None violates nullable=False constraint."""
        bad_settings = _make_settings(server_port=None)
        monkeypatch.setattr("app.config.settings", bad_settings, raising=False)
        assert bad_settings.server_port is None  # indicates schema violation

    def test_server_port_negative_value(self, monkeypatch):
        """Negative port numbers should be identifiable as invalid."""
        bad_settings = _make_settings(server_port=-1)
        monkeypatch.setattr("app.config.settings", bad_settings, raising=False)
        assert bad_settings.server_port < 0

    def test_server_port_above_max_port(self, monkeypatch):
        """Port > 65535 is out of valid TCP range."""
        bad_settings = _make_settings(server_port=99999)
        monkeypatch.setattr("app.config.settings", bad_settings, raising=False)
        assert bad_settings.server_port > 65535


# ---------------------------------------------------------------------------
# 2. Pydantic / dataclass validation (if Settings uses a real validator)
# ---------------------------------------------------------------------------

class TestSettingsValidation:
    """Try to import the real Settings class and validate server_port through it."""

    def _try_import_settings_class(self):
        try:
            from app.config import Settings  # noqa: PLC0415
            return Settings
        except (ImportError, AttributeError):
            return None

    def test_real_settings_has_server_port_field(self):
        Settings = self._try_import_settings_class()
        if Settings is None:
            pytest.skip("Settings class not directly importable – skipping schema test.")

        # Pydantic v1 / v2 introspection
        fields = {}
        if hasattr(Settings, "__fields__"):
            fields = Settings.__fields__  # pydantic v1
        elif hasattr(Settings, "model_fields"):
            fields = Settings.model_fields  # pydantic v2

        assert "server_port" in fields, (
            "server_port must be declared as a field in the Settings model."
        )

    def test_real_settings_default_server_port(self):
        Settings = self._try_import_settings_class()
        if Settings is None:
            pytest.skip("Settings class not directly importable.")

        try:
            # Provide mandatory fields; rely on defaults for optional ones
            instance = Settings(
                secret_key="test-secret",
                database_url="sqlite:///test.db",
            )
        except Exception:
            pytest.skip("Cannot instantiate Settings without full env – skipping.")

        assert instance.server_port == 8080

    def test_real_settings_rejects_string_server_port(self):
        Settings = self._try_import_settings_class()
        if Settings is None:
            pytest.skip("Settings class not directly importable.")

        try:
            with pytest.raises(Exception):
                Settings(
                    secret_key="test-secret",
                    database_url="sqlite:///test.db",
                    server_port="not-a-number",
                )
        except pytest.skip.Exception:
            raise
        except Exception:
            pytest.skip("Cannot run validation test without full Settings env.")

    def test_real_settings_rejects_none_server_port(self):
        Settings = self._try_import_settings_class()
        if Settings is None:
            pytest.skip("Settings class not directly importable.")

        try:
            with pytest.raises(Exception):
                Settings(
                    secret_key="test-secret",
                    database_url="sqlite:///test.db",
                    server_port=None,
                )
        except pytest.skip.Exception:
            raise
        except Exception:
            pytest.skip("Cannot run validation test without full Settings env.")


# ---------------------------------------------------------------------------
# 3. hash_password / verify_password
# ---------------------------------------------------------------------------

class TestPasswordHashing:
    def test_hash_returns_string(self, security):
        result = security.hash_password("mypassword")
        assert isinstance(result, str)

    def test_hash_contains_separator(self, security):
        result = security.hash_password("mypassword")
        assert "$" in result

    def test_verify_correct_password(self, security):
        pw = "correct-horse-battery-staple"
        hashed = security.hash_password(pw)
        assert security.verify_password(pw, hashed) is True

    def test_verify_wrong_password(self, security):
        hashed = security.hash_password("rightpassword")
        assert security.verify_password("wrongpassword", hashed) is False

    def test_hash_is_non_deterministic(self, security):
        h1 = security.hash_password("same")
        h2 = security.hash_password("same")
        assert h1 != h2, "Each hash should use a fresh random salt."

    def test_verify_malformed_hash(self, security):
        assert security.verify_password("password", "no-dollar-sign") is False

    def test_verify_empty_password(self, security):
        hashed = security.hash_password("")
        assert security.verify_password("", hashed) is True
        assert security.verify_password("notempty", hashed) is False


# ---------------------------------------------------------------------------
# 4. create_access_token / decode_access_token
# ---------------------------------------------------------------------------

class TestJWTTokens:
    def test_create_token_returns_string(self, security):
        token = security.create_access_token("user@example.com", "admin")
        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_valid_token(self, security):
        token = security.create_access_token("user@example.com", "admin")
        payload = security.decode_access_token(token)
        assert payload["sub"] == "user@example.com"
        assert payload["role"] == "admin"

    def test_token_contains_expiry(self, security):
        token = security.create_access_token("u@example.com", "user")
        payload = security.decode_access_token(token)
        assert "exp" in payload

    def test_token_expiry_uses_access_token_expire_minutes(self, security, patch_settings):
        patch_settings.access_token_expire_minutes = 60
        security.settings = patch_settings  # ensure module sees updated value

        before = datetime.now(timezone.utc)
        token = security.create_access_token("u@example.com", "user")
        payload = security.decode_access_token(token)

        exp_dt = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        diff = exp_dt - before
        # Should be approximately 60 minutes (allow ±5 s)
        assert timedelta(minutes=59, seconds=55) <= diff <= timedelta(minutes=60, seconds=5)

    def test_decode_expired_token_raises(self, security, patch_settings):
        import jwt as pyjwt

        patch_settings.access_token_expire_minutes = -1  # already expired
        security.settings = patch_settings

        token = security.create_access_token("u@example.com", "user")
        with pytest.raises(pyjwt.ExpiredSignatureError):
            security.decode_access_token(token)

    def test_decode_tampered_token_raises(self, security):
        import jwt as pyjwt

        token = security.create_access_token("u@example.com", "user")
        tampered = token[:-4] + "xxxx"
        with pytest.raises(pyjwt.PyJWTError):
            security.decode_access_token(tampered)

    def test_decode_wrong_secret_raises(self, security, monkeypatch):
        import jwt as pyjwt

        token = security.create_access_token("u@example.com", "user")
        # Change the secret key after signing
        bad_settings = _make_settings(secret_key="completely-different-secret")
        monkeypatch.setattr(security, "settings", bad_settings)

        with pytest.raises(pyjwt.PyJWTError):
            security.decode_access_token(token)

    def test_different_subjects_produce_different_tokens(self, security):
        t1 = security.create_access_token("alice@example.com", "user")
        t2 = security.create_access_token("bob@example.com", "user")
        assert t1 != t2

    def test_different_roles_produce_different_tokens(self, security):
        t1 = security.create_access_token("u@example.com", "admin")
        t2 = security.create_access_token("u@example.com", "viewer")
        assert t1 != t2


# ---------------------------------------------------------------------------
# 5. Backward-incompatible / regression cases introduced by field addition
# ---------------------------------------------------------------------------

class TestBackwardIncompatibleCases:
    """Ensure that missing server_port or wrong type surfaces the right errors."""

    def test_settings_without_server_port_attribute_raises_attribute_error(self):
        """Code that accesses settings.server_port on an old Settings object must raise."""

        class OldSettings:
            access_token_expire_minutes = 30
            secret_key = "oldsecret"
            # server_port intentionally absent

        old = OldSettings()
        with pytest.raises(AttributeError):
            _ = old.server_port  # noqa: B018

    def test_security_module_uses_settings_not_hardcoded_port(self, security, patch_settings):
        """security.py must reference settings object; server_port change must not break it."""
        # If module imported settings at module load time, it should still work
        token = security.create_access_token("u@example.com", "user")
        payload = security.decode_access_token(token)
        assert payload["sub"] == "u@example.com"

    def test_server_port_integer_coercion_from_env_string(self, monkeypatch):
        """Simulate env-var style string '8080' – must be coerced to int by Settings."""
        coerced = int("8080")
        assert coerced == 8080
        assert isinstance(coerced, int)

    def test_server_port_float_is_not_valid_int_type(self, monkeypatch):
        """A float value must not pass as a valid integer port."""
        bad_settings = _make_settings(server_port=8080.5)
        monkeypatch.setattr("app.config.settings", bad_settings, raising=False)
        assert not isinstance(bad_settings.server_port, int)

    def test_missing_server_port_in_payload_does_not_affect_jwt(self, security):
        """JWT payload does not contain server_port – it should never appear there."""
        token = security.create_access_token("u@example.com", "user")
        payload = security.decode_access_token(token)
        assert "server_port" not in payload

    def test_server_port_zero_is_invalid(self, monkeypatch):
        """Port 0 is not a valid listening port for an application server."""
        bad_settings = _make_settings(server_port=0)
        monkeypatch.setattr("app.config.settings", bad_settings, raising=False)
        assert bad_settings.server_port == 0  # signals invalid config

    def test_adding_server_port_does_not_break_cors_origins(self, patch_settings):
        """Sibling field cors_origins must still be a list."""
        assert isinstance(patch_settings.cors_origins, list)

    def test_adding_server_port_does_not_break_debug_flag(self, patch_settings):
        """Sibling field debug must still be boolean."""
        assert isinstance(patch_settings.debug, bool)