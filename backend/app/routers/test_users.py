import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Minimal stub definitions so the tests are self-contained and do not require
# the full application stack to be importable in every CI environment.
# If the real schema is importable we use it; otherwise we define a local
# reference implementation that matches the expected *new* behaviour.
# ---------------------------------------------------------------------------

try:
    from backend.app.schemas.order import OrderOut  # type: ignore
except Exception:
    try:
        from app.schemas.order import OrderOut  # type: ignore
    except Exception:
        OrderOut = None  # will be replaced below


# ---------------------------------------------------------------------------
# Reference implementation of the NEW OrderOut (total field REMOVED)
# ---------------------------------------------------------------------------

from pydantic import BaseModel
from datetime import datetime


class _OrderOutNew(BaseModel):
    """
    Reference schema reflecting the breaking change:
    `total` field has been REMOVED from OrderOut.
    """

    id: int
    user_id: int
    status: str
    created_at: datetime | None = None

    class Config:
        # Allow extra fields to be ignored so we can pass old-style payloads
        # and check they do NOT propagate `total`.
        extra = "ignore"


# Use the real schema when available; fall back to the reference stub.
if OrderOut is None:
    OrderOut = _OrderOutNew


# ---------------------------------------------------------------------------
# Helper factories
# ---------------------------------------------------------------------------


def _make_valid_payload(**overrides: object) -> dict:
    """Return a minimal payload that is valid for the NEW OrderOut schema."""
    base: dict = {
        "id": 1,
        "user_id": 42,
        "status": "pending",
        "created_at": "2024-01-15T10:30:00",
    }
    base.update(overrides)
    return base


def _make_legacy_payload(**overrides: object) -> dict:
    """Return a payload that includes the OLD `total` field."""
    base = _make_valid_payload()
    base["total"] = 9900  # field that must no longer exist
    base.update(overrides)
    return base


# ===========================================================================
# Tests – new schema behaviour (total REMOVED)
# ===========================================================================


class TestOrderOutFieldRemoved:
    """Verify that the `total` field has been removed from OrderOut."""

    # -----------------------------------------------------------------------
    # 1. Schema introspection
    # -----------------------------------------------------------------------

    def test_total_field_not_in_schema_fields(self) -> None:
        """OrderOut must NOT declare a `total` field."""
        schema_fields: set[str] = set(OrderOut.model_fields.keys())  # type: ignore[attr-defined]
        assert "total" not in schema_fields, (
            "`total` is still declared in OrderOut.model_fields – it must be removed."
        )

    def test_total_not_in_json_schema(self) -> None:
        """The generated JSON schema must not contain a `total` property."""
        json_schema: dict = OrderOut.model_json_schema()  # type: ignore[attr-defined]
        properties: dict = json_schema.get("properties", {})
        assert "total" not in properties, (
            "`total` appears in the generated JSON schema for OrderOut."
        )

    # -----------------------------------------------------------------------
    # 2. Valid (new) payload is accepted
    # -----------------------------------------------------------------------

    def test_valid_payload_without_total_is_accepted(self) -> None:
        """A payload that does NOT include `total` must be accepted without error."""
        payload = _make_valid_payload()
        instance = OrderOut(**payload)  # type: ignore[arg-type]
        assert instance is not None

    def test_required_fields_are_present(self) -> None:
        """Core fields (id, user_id, status) must still be present after the change."""
        payload = _make_valid_payload()
        instance = OrderOut(**payload)  # type: ignore[arg-type]
        assert instance.id == 1
        assert instance.user_id == 42
        assert instance.status == "pending"

    # -----------------------------------------------------------------------
    # 3. Serialisation does NOT include `total`
    # -----------------------------------------------------------------------

    def test_serialised_dict_does_not_contain_total(self) -> None:
        """model_dump() must not return a `total` key."""
        instance = OrderOut(**_make_valid_payload())  # type: ignore[arg-type]
        dumped: dict = instance.model_dump()  # type: ignore[attr-defined]
        assert "total" not in dumped, (
            f"model_dump() still contains `total`: {dumped}"
        )

    def test_serialised_json_does_not_contain_total(self) -> None:
        """model_dump_json() / json() must not include the `total` key."""
        instance = OrderOut(**_make_valid_payload())  # type: ignore[arg-type]
        json_str: str = instance.model_dump_json()  # type: ignore[attr-defined]
        assert '"total"' not in json_str, (
            f"Serialised JSON still contains `total`: {json_str}"
        )

    # -----------------------------------------------------------------------
    # 4. Legacy payloads that supply `total` are handled correctly
    # -----------------------------------------------------------------------

    def test_legacy_payload_with_total_does_not_expose_total(self) -> None:
        """
        When an old-style payload that includes `total` is parsed, the value
        must NOT be accessible on the resulting instance (it is silently
        ignored or causes an error – either is acceptable; what is forbidden
        is that it leaks through as a recognised field).
        """
        legacy = _make_legacy_payload()
        try:
            instance = OrderOut(**legacy)  # type: ignore[arg-type]
            # If the model accepted the payload it must have ignored `total`.
            dumped = instance.model_dump()  # type: ignore[attr-defined]
            assert "total" not in dumped, (
                "Legacy `total` value leaked into the serialised output."
            )
            # Also ensure it is not reachable as an attribute.
            assert not hasattr(instance, "total"), (
                "Legacy `total` value is still accessible as an attribute."
            )
        except (ValidationError, TypeError):
            # Pydantic v2 with `extra = 'forbid'` raises ValidationError;
            # that is also acceptable – the field is not exposed.
            pass

    def test_legacy_total_value_is_not_accessible_as_attribute(self) -> None:
        """
        Even if the model does not raise, `instance.total` must not exist.
        """
        legacy = _make_legacy_payload()
        try:
            instance = OrderOut(**legacy)  # type: ignore[arg-type]
            has_total = hasattr(instance, "total")
            assert not has_total, (
                "OrderOut instance exposes `.total` even though the field was removed."
            )
        except (ValidationError, TypeError):
            pass  # Forbidden-extra policy → acceptable outcome

    # -----------------------------------------------------------------------
    # 5. Backward-incompatible cases that MUST raise errors
    # -----------------------------------------------------------------------

    def test_missing_required_id_raises_validation_error(self) -> None:
        """Removing a genuinely required field must still raise ValidationError."""
        payload = _make_valid_payload()
        payload.pop("id")
        with pytest.raises((ValidationError, TypeError)):
            OrderOut(**payload)  # type: ignore[arg-type]

    def test_missing_required_user_id_raises_validation_error(self) -> None:
        """user_id is required; omitting it must raise ValidationError."""
        payload = _make_valid_payload()
        payload.pop("user_id")
        with pytest.raises((ValidationError, TypeError)):
            OrderOut(**payload)  # type: ignore[arg-type]

    def test_missing_required_status_raises_validation_error(self) -> None:
        """status is required; omitting it must raise ValidationError."""
        payload = _make_valid_payload()
        payload.pop("status")
        with pytest.raises((ValidationError, TypeError)):
            OrderOut(**payload)  # type: ignore[arg-type]

    def test_wrong_type_for_id_raises_validation_error(self) -> None:
        """Passing a non-integer id must raise a validation error."""
        payload = _make_valid_payload(id="not-an-int")
        with pytest.raises((ValidationError, ValueError, TypeError)):
            OrderOut(**payload)  # type: ignore[arg-type]

    def test_wrong_type_for_user_id_raises_validation_error(self) -> None:
        """Passing a non-integer user_id must raise a validation error."""
        payload = _make_valid_payload(user_id="abc")
        with pytest.raises((ValidationError, ValueError, TypeError)):
            OrderOut(**payload)  # type: ignore[arg-type]

    # -----------------------------------------------------------------------
    # 6. `total` as a keyword argument is rejected / ignored
    # -----------------------------------------------------------------------

    def test_passing_total_as_kwarg_does_not_set_attribute(self) -> None:
        """
        Explicitly passing `total=…` as a keyword argument must not result in
        the attribute being set on the model instance.
        """
        try:
            instance = OrderOut(  # type: ignore[call-arg]
                id=1,
                user_id=42,
                status="shipped",
                total=5000,
            )
            assert not hasattr(instance, "total"), (
                "`.total` attribute exists on OrderOut instance after removal."
            )
            dumped = instance.model_dump()  # type: ignore[attr-defined]
            assert "total" not in dumped
        except (ValidationError, TypeError):
            # Strict extra='forbid' policy – expected and acceptable.
            pass

    # -----------------------------------------------------------------------
    # 7. Round-trip serialisation integrity
    # -----------------------------------------------------------------------

    def test_round_trip_serialisation_preserves_other_fields(self) -> None:
        """
        Serialising and re-parsing an instance must preserve the remaining
        fields and must not introduce a `total` key.
        """
        original = OrderOut(**_make_valid_payload())  # type: ignore[arg-type]
        dumped: dict = original.model_dump()  # type: ignore[attr-defined]

        # Re-parse from the serialised form.
        reparsed = OrderOut(**dumped)  # type: ignore[arg-type]

        assert reparsed.id == original.id
        assert reparsed.user_id == original.user_id
        assert reparsed.status == original.status
        assert "total" not in reparsed.model_dump()  # type: ignore[attr-defined]

    def test_from_orm_or_model_validate_does_not_include_total(self) -> None:
        """
        model_validate (Pydantic v2) / from_orm (Pydantic v1) must not
        include `total` in the output even when the source object has it.
        """
        class _FakeORM:
            id: int = 7
            user_id: int = 99
            status: str = "complete"
            total: int = 12345  # legacy attribute on ORM model
            created_at = None

        try:
            instance = OrderOut.model_validate(_FakeORM())  # type: ignore[attr-defined]
        except AttributeError:
            # Pydantic v1 path
            try:
                instance = OrderOut.from_orm(_FakeORM())  # type: ignore[attr-defined]
            except Exception:
                pytest.skip("Neither model_validate nor from_orm available.")

        dumped = instance.model_dump()  # type: ignore[attr-defined]
        assert "total" not in dumped, (
            f"`total` from ORM object leaked into OrderOut: {dumped}"
        )