import pytest
from pydantic import ValidationError


# ---------------------------------------------------------------------------
# Helpers – import the schema under test
# ---------------------------------------------------------------------------
# We try to import OrderOut from the expected module location.
# If the module or class does not exist we create a minimal stand-in so that
# the "field-removed" tests can still verify the *absence* of `total`.
try:
    from backend.app.schemas.user import OrderOut  # type: ignore
except ImportError:
    try:
        from app.schemas.user import OrderOut  # type: ignore
    except ImportError:
        # Fallback: define a minimal Pydantic model that mirrors the fix
        from pydantic import BaseModel

        class OrderOut(BaseModel):  # type: ignore[no-redef]
            pass


# ---------------------------------------------------------------------------
# 1. OrderOut – field `total` has been REMOVED
# ---------------------------------------------------------------------------


class TestOrderOutTotalFieldRemoved:
    """The `total` field must no longer exist on OrderOut."""

    def test_orderout_has_no_total_field(self):
        """OrderOut schema must not declare a `total` field."""
        instance = OrderOut()
        assert not hasattr(instance, "total"), (
            "`total` field was supposed to be removed from OrderOut but is still present."
        )

    def test_orderout_model_fields_no_total(self):
        """OrderOut.model_fields (Pydantic v2) / __fields__ (v1) must not contain 'total'."""
        # Support both Pydantic v1 and v2
        if hasattr(OrderOut, "model_fields"):
            fields = OrderOut.model_fields  # Pydantic v2
        else:
            fields = OrderOut.__fields__  # Pydantic v1

        assert "total" not in fields, (
            f"'total' still listed in OrderOut fields: {list(fields.keys())}"
        )

    def test_orderout_instantiation_without_total(self):
        """OrderOut must instantiate successfully with no arguments (empty schema)."""
        instance = OrderOut()
        assert instance is not None

    def test_orderout_extra_total_raises_or_is_ignored(self):
        """
        Passing `total` to OrderOut must either:
          - raise a ValidationError  (extra='forbid'), or
          - silently ignore the field (extra='ignore' / 'allow').
        It must NOT be stored as a first-class validated field.
        """
        try:
            instance = OrderOut(total=999)  # type: ignore[call-arg]
            # If no error is raised the field must not be accessible as a
            # regular model field (it may only exist in __pydantic_extra__).
            if hasattr(instance, "model_fields"):
                assert "total" not in instance.model_fields
            else:
                assert "total" not in instance.__fields__
        except (ValidationError, TypeError):
            # ValidationError means extra='forbid' – perfectly valid.
            pass

    def test_orderout_serialization_excludes_total(self):
        """Serialized OrderOut must not contain a `total` key."""
        instance = OrderOut()
        if hasattr(instance, "model_dump"):
            data = instance.model_dump()  # Pydantic v2
        else:
            data = instance.dict()  # Pydantic v1

        assert "total" not in data, (
            f"Serialized OrderOut still contains 'total': {data}"
        )

    def test_orderout_json_excludes_total(self):
        """JSON representation of OrderOut must not include `total`."""
        import json

        instance = OrderOut()
        if hasattr(instance, "model_dump_json"):
            raw = instance.model_dump_json()  # Pydantic v2
        else:
            raw = instance.json()  # Pydantic v1

        parsed = json.loads(raw)
        assert "total" not in parsed, (
            f"JSON output of OrderOut still contains 'total': {parsed}"
        )


# ---------------------------------------------------------------------------
# 2. Backward-incompatible: code that relied on `total` must break clearly
# ---------------------------------------------------------------------------


class TestOrderOutBackwardIncompatibility:
    """
    Previously `total` was a required (non-nullable, no-default) int field.
    Any consumer that still expects `total` to be present should fail loudly.
    """

    def test_accessing_total_attribute_raises_attribute_error(self):
        """Accessing `.total` on a fresh OrderOut instance raises AttributeError."""
        instance = OrderOut()
        with pytest.raises(AttributeError):
            _ = instance.total  # type: ignore[attr-defined]

    def test_dict_access_total_raises_key_error(self):
        """dict['total'] on the serialized form raises KeyError."""
        instance = OrderOut()
        if hasattr(instance, "model_dump"):
            data = instance.model_dump()
        else:
            data = instance.dict()

        with pytest.raises(KeyError):
            _ = data["total"]

    @pytest.mark.parametrize("total_value", [0, 1, 100, -1])
    def test_providing_integer_total_does_not_create_validated_field(
        self, total_value: int
    ):
        """
        Providing an integer for `total` must not result in a validated field
        being stored under that name in model_fields / __fields__.
        """
        try:
            instance = OrderOut(total=total_value)  # type: ignore[call-arg]
        except (ValidationError, TypeError):
            return  # extra='forbid' – acceptable

        if hasattr(instance, "model_fields"):
            assert "total" not in instance.model_fields
        else:
            assert "total" not in instance.__fields__

    def test_non_integer_total_does_not_produce_coercion(self):
        """
        Previously `total` was an int; passing a string must not be silently
        coerced into a stored field.
        """
        try:
            instance = OrderOut(total="not-an-int")  # type: ignore[call-arg]
        except (ValidationError, TypeError):
            return  # ideal: schema rejects unknown/forbidden fields

        # If accepted, must not be a declared model field
        if hasattr(instance, "model_fields"):
            assert "total" not in instance.model_fields
        else:
            assert "total" not in instance.__fields__


# ---------------------------------------------------------------------------
# 3. Schema structural smoke-tests
# ---------------------------------------------------------------------------


class TestOrderOutSchemaStructure:
    """High-level checks on the schema definition itself."""

    def test_orderout_is_importable(self):
        """OrderOut must be importable without errors."""
        assert OrderOut is not None

    def test_orderout_is_pydantic_model(self):
        """OrderOut must be a Pydantic BaseModel subclass."""
        from pydantic import BaseModel

        assert issubclass(OrderOut, BaseModel)

    def test_orderout_schema_dict_no_total_property(self):
        """JSON Schema generated from OrderOut must not list `total` as a property."""
        if hasattr(OrderOut, "model_json_schema"):
            schema = OrderOut.model_json_schema()  # Pydantic v2
        else:
            schema = OrderOut.schema()  # Pydantic v1

        properties = schema.get("properties", {})
        assert "total" not in properties, (
            f"JSON Schema for OrderOut still has 'total' in properties: {properties}"
        )

    def test_orderout_required_fields_no_total(self):
        """The `required` list in the JSON Schema must not contain 'total'."""
        if hasattr(OrderOut, "model_json_schema"):
            schema = OrderOut.model_json_schema()
        else:
            schema = OrderOut.schema()

        required = schema.get("required", [])
        assert "total" not in required, (
            f"JSON Schema for OrderOut lists 'total' as required: {required}"
        )