import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Helpers – we try to import OrderOut from wherever it may live.
# If the import path is wrong the tests will fail with a clear ImportError.
# ---------------------------------------------------------------------------
try:
    from backend.app.routers.users import OrderOut
except ImportError:
    try:
        from app.routers.users import OrderOut
    except ImportError:
        from app.schemas import OrderOut  # fallback


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture()
def minimal_order_payload() -> dict:
    """A payload that intentionally does NOT include 'total'."""
    return {
        "id": 1,
        "user_id": 42,
        "status": "pending",
    }


@pytest.fixture()
def full_order_payload_without_total() -> dict:
    """Realistic payload with no 'total' field."""
    return {
        "id": 99,
        "user_id": 7,
        "status": "completed",
        "items": [],
    }


# ---------------------------------------------------------------------------
# 1. Field-removed: 'total' must NOT appear in the schema
# ---------------------------------------------------------------------------

class TestTotalFieldRemoved:
    def test_orderout_has_no_total_field(self) -> None:
        """OrderOut schema must not define a 'total' field after removal."""
        assert "total" not in OrderOut.model_fields, (
            "'total' field was removed from OrderOut but is still declared."
        )

    def test_orderout_model_fields_annotation_absent(self) -> None:
        """'total' must not appear in __annotations__ either."""
        annotations = getattr(OrderOut, "__annotations__", {})
        assert "total" not in annotations, (
            "'total' is still present in OrderOut.__annotations__."
        )


# ---------------------------------------------------------------------------
# 2. Serialisation: providing 'total' is either ignored or raises an error
# ---------------------------------------------------------------------------

class TestTotalSerialisation:
    def test_payload_with_total_is_rejected_or_stripped(
        self, minimal_order_payload: dict
    ) -> None:
        """
        When a client sends 'total', the model must either:
          a) raise a ValidationError (strict / extra='forbid'), or
          b) silently strip it (extra='ignore').
        It must NEVER silently pass 'total' through as a model attribute.
        """
        payload_with_total = {**minimal_order_payload, "total": 1000}

        try:
            instance = OrderOut(**payload_with_total)
            # If construction succeeded, 'total' must not be an attribute
            assert not hasattr(instance, "total"), (
                "OrderOut accepted 'total' and exposed it as an attribute, "
                "but the field was removed."
            )
        except (ValidationError, TypeError):
            # Strict mode – extra fields cause a validation error; this is fine.
            pass

    def test_serialised_output_has_no_total_key(
        self, minimal_order_payload: dict
    ) -> None:
        """Serialised dict / JSON must not contain 'total'."""
        try:
            instance = OrderOut(**minimal_order_payload)
        except (ValidationError, TypeError):
            pytest.skip("Model requires additional mandatory fields not in fixture.")

        serialised: dict = instance.model_dump()
        assert "total" not in serialised, (
            "'total' key appears in serialised OrderOut output after field removal."
        )

    def test_json_output_has_no_total_key(
        self, minimal_order_payload: dict
    ) -> None:
        """JSON string must not contain the 'total' key."""
        import json

        try:
            instance = OrderOut(**minimal_order_payload)
        except (ValidationError, TypeError):
            pytest.skip("Model requires additional mandatory fields not in fixture.")

        json_data: dict = json.loads(instance.model_dump_json())
        assert "total" not in json_data, (
            "'total' key appears in JSON output after field removal."
        )


# ---------------------------------------------------------------------------
# 3. Backward-incompatible cases: old consumers that rely on 'total'
# ---------------------------------------------------------------------------

class TestBackwardIncompatibility:
    def test_accessing_total_attribute_raises(
        self, minimal_order_payload: dict
    ) -> None:
        """
        Code that accesses instance.total should raise AttributeError,
        confirming the field is truly gone.
        """
        try:
            instance = OrderOut(**minimal_order_payload)
        except (ValidationError, TypeError):
            pytest.skip("Model requires additional mandatory fields not in fixture.")

        with pytest.raises(AttributeError):
            _ = instance.total  # type: ignore[attr-defined]

    @pytest.mark.parametrize("total_value", [0, -1, 9999, None])
    def test_various_total_values_do_not_leak(
        self, minimal_order_payload: dict, total_value: object
    ) -> None:
        """
        None of the previously-valid 'total' values should now appear in
        the model's output regardless of what was sent in.
        """
        payload = {**minimal_order_payload, "total": total_value}

        try:
            instance = OrderOut(**payload)
        except (ValidationError, TypeError):
            # Model explicitly forbids extra fields – correct behaviour.
            return

        serialised = instance.model_dump()
        assert "total" not in serialised, (
            f"'total' with value {total_value!r} leaked into serialised output."
        )

    def test_old_dict_with_total_does_not_silently_corrupt(
        self, full_order_payload_without_total: dict
    ) -> None:
        """
        Simulates an old service that passes a full dict including 'total'.
        The resulting model must not expose 'total' in any form.
        """
        legacy_payload = {**full_order_payload_without_total, "total": 250}

        try:
            instance = OrderOut(**legacy_payload)
        except (ValidationError, TypeError):
            return  # strict rejection – acceptable

        assert "total" not in instance.model_dump(), (
            "Legacy 'total' value silently corrupted the new OrderOut instance."
        )


# ---------------------------------------------------------------------------
# 4. Valid construction without 'total'
# ---------------------------------------------------------------------------

class TestValidConstructionWithoutTotal:
    def test_construct_without_total_succeeds(
        self, minimal_order_payload: dict
    ) -> None:
        """OrderOut must be constructable without supplying 'total'."""
        try:
            instance = OrderOut(**minimal_order_payload)
            assert instance is not None
        except ValidationError as exc:
            # Only acceptable if the error is about something other than 'total'
            error_fields = {e["loc"][0] for e in exc.errors() if e["loc"]}
            assert "total" not in error_fields, (
                "ValidationError was raised because 'total' is still required: "
                f"{exc}"
            )

    def test_model_dump_returns_dict(self, minimal_order_payload: dict) -> None:
        """model_dump() must return a plain dict when 'total' is absent."""
        try:
            instance = OrderOut(**minimal_order_payload)
        except (ValidationError, TypeError):
            pytest.skip("Model requires additional mandatory fields not in fixture.")

        result = instance.model_dump()
        assert isinstance(result, dict)
        assert "total" not in result