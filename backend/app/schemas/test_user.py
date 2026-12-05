"""
Tests for OrderOut schema after removal of the `total` field.

Conventions followed:
- All function signatures use type hints (no Any, use X | None for optional).
- Tests verify that the new behaviour (field removed) is correct and that
  backward-incompatible usage raises the right errors.
"""

import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Helpers – lazy import so the test file is importable even if the app is not
# yet fully wired.  We import inside each test / fixture where needed.
# ---------------------------------------------------------------------------

def _import_order_out():
    """Import OrderOut from the schemas module."""
    try:
        from backend.app.schemas.user import OrderOut  # noqa: PLC0415
        return OrderOut
    except ImportError:
        from app.schemas.user import OrderOut  # noqa: PLC0415
        return OrderOut


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def order_out_cls():
    """Return the OrderOut Pydantic model class."""
    return _import_order_out()


@pytest.fixture()
def minimal_valid_payload() -> dict:
    """
    Return the minimal payload that should be valid for OrderOut
    AFTER the `total` field has been removed.
    Adjust keys to match whatever non-total fields the schema actually has.
    """
    return {
        "id": 1,
        "user_id": 42,
        "status": "pending",
    }


# ---------------------------------------------------------------------------
# 1. Serialization tests – `total` must NOT appear in the output
# ---------------------------------------------------------------------------

class TestTotalFieldRemoved:
    """Verify that `total` is gone from OrderOut after the breaking change."""

    def test_orderout_has_no_total_field(self, order_out_cls) -> None:
        """OrderOut must not declare `total` as a model field."""
        assert "total" not in order_out_cls.model_fields, (
            "`total` field should have been removed from OrderOut but is still present."
        )

    def test_serialised_dict_has_no_total_key(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """Serialised output must not contain a `total` key."""
        instance = order_out_cls(**minimal_valid_payload)
        serialised: dict = instance.model_dump()
        assert "total" not in serialised, (
            f"Serialised OrderOut still contains 'total': {serialised}"
        )

    def test_serialised_json_has_no_total_key(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """JSON representation must not contain a `total` key."""
        instance = order_out_cls(**minimal_valid_payload)
        json_str: str = instance.model_dump_json()
        assert '"total"' not in json_str, (
            f"JSON output of OrderOut still contains 'total': {json_str}"
        )


# ---------------------------------------------------------------------------
# 2. Backward-incompatible cases – supplying `total` must be rejected / ignored
# ---------------------------------------------------------------------------

class TestTotalFieldBackwardIncompatibility:
    """
    Before the change, callers supplied `total: int`.
    After the change that field is gone; passing it must either raise a
    ValidationError (strict mode) or be silently ignored (permissive mode).
    We test both expectations so teams can pick the appropriate one.
    """

    def test_passing_total_raises_validation_error_in_strict_mode(
        self, order_out_cls
    ) -> None:
        """
        In strict / no-extra-fields mode, supplying `total` should raise
        ValidationError because the field no longer exists.
        """
        payload = {
            "id": 1,
            "user_id": 42,
            "status": "pending",
            "total": 9999,  # removed field – should be rejected
        }

        # Check model config to decide expected behaviour.
        extra_setting = getattr(
            getattr(order_out_cls, "model_config", {}), "get", lambda k, d=None: d
        )("extra", None)

        if extra_setting == "forbid":
            with pytest.raises(ValidationError) as exc_info:
                order_out_cls(**payload)
            errors = exc_info.value.errors()
            error_types = [e["type"] for e in errors]
            assert any(
                t in ("extra_forbidden", "value_error") for t in error_types
            ), f"Expected extra_forbidden or value_error, got: {error_types}"
        else:
            # Model allows or ignores extra fields – `total` must not leak out.
            instance = order_out_cls(**payload)
            assert "total" not in instance.model_dump(), (
                "Even when extra fields are allowed, `total` must not appear "
                "in the serialised output."
            )

    def test_total_int_none_is_not_accepted(self, order_out_cls) -> None:
        """
        Passing `total=None` (which was nullable=False before) must not
        silently produce an instance where `total` appears as None.
        """
        payload = {
            "id": 1,
            "user_id": 42,
            "status": "pending",
            "total": None,
        }
        extra_setting = getattr(
            getattr(order_out_cls, "model_config", {}), "get", lambda k, d=None: d
        )("extra", None)

        if extra_setting == "forbid":
            with pytest.raises(ValidationError):
                order_out_cls(**payload)
        else:
            instance = order_out_cls(**payload)
            output = instance.model_dump()
            assert "total" not in output or output.get("total") is None and False, (
                "`total` must not exist in serialised output regardless of the value passed."
            )

    def test_total_wrong_type_is_not_accepted(self, order_out_cls) -> None:
        """
        Passing `total` with the wrong type (e.g. str) must not produce a
        valid instance that exposes the value.
        """
        payload = {
            "id": 1,
            "user_id": 42,
            "status": "pending",
            "total": "not-an-int",
        }
        extra_setting = getattr(
            getattr(order_out_cls, "model_config", {}), "get", lambda k, d=None: d
        )("extra", None)

        if extra_setting == "forbid":
            with pytest.raises(ValidationError):
                order_out_cls(**payload)
        else:
            instance = order_out_cls(**payload)
            assert "total" not in instance.model_dump()


# ---------------------------------------------------------------------------
# 3. Valid construction without `total`
# ---------------------------------------------------------------------------

class TestOrderOutValidConstruction:
    """Positive tests: OrderOut should still work correctly without `total`."""

    def test_create_with_minimum_required_fields(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """OrderOut must be constructible with only the non-total required fields."""
        instance = order_out_cls(**minimal_valid_payload)
        assert instance is not None

    def test_id_field_is_preserved(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """The `id` field value must survive round-trip serialisation."""
        instance = order_out_cls(**minimal_valid_payload)
        assert instance.model_dump()["id"] == minimal_valid_payload["id"]

    def test_user_id_field_is_preserved(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """The `user_id` field value must survive round-trip serialisation."""
        instance = order_out_cls(**minimal_valid_payload)
        assert instance.model_dump()["user_id"] == minimal_valid_payload["user_id"]

    def test_status_field_is_preserved(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """The `status` field value must survive round-trip serialisation."""
        instance = order_out_cls(**minimal_valid_payload)
        assert instance.model_dump()["status"] == minimal_valid_payload["status"]

    def test_empty_payload_raises_validation_error(self, order_out_cls) -> None:
        """An empty payload must raise ValidationError (required fields missing)."""
        with pytest.raises(ValidationError):
            order_out_cls()

    def test_model_dump_returns_dict(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """model_dump() must return a dict instance."""
        instance = order_out_cls(**minimal_valid_payload)
        result = instance.model_dump()
        assert isinstance(result, dict)

    def test_model_dump_json_returns_str(
        self, order_out_cls, minimal_valid_payload: dict
    ) -> None:
        """model_dump_json() must return a str instance."""
        instance = order_out_cls(**minimal_valid_payload)
        result: str = instance.model_dump_json()
        assert isinstance(result, str)


# ---------------------------------------------------------------------------
# 4. Schema-level introspection
# ---------------------------------------------------------------------------

class TestOrderOutSchemaIntrospection:
    """Verify the JSON schema does not advertise `total` as a property."""

    def test_json_schema_has_no_total_property(self, order_out_cls) -> None:
        """The generated JSON schema must not include `total` under 'properties'."""
        schema: dict = order_out_cls.model_json_schema()
        properties: dict = schema.get("properties", {})
        assert "total" not in properties, (
            f"JSON schema still advertises 'total' property: {properties}"
        )

    def test_json_schema_total_not_required(self, order_out_cls) -> None:
        """Even if `total` somehow slipped in, it must not be in 'required'."""
        schema: dict = order_out_cls.model_json_schema()
        required: list = schema.get("required", [])
        assert "total" not in required, (
            f"`total` must not be in the required list: {required}"
        )